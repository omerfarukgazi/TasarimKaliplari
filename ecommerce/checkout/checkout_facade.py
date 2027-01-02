from __future__ import annotations

from ecommerce.checkout.checkout_request import CheckoutRequest, CheckoutResult, OrderType
from ecommerce.decorators import (
    CouponDecorator,
    ExpressDeliveryDecorator,
    GiftWrapDecorator,
    InsuranceDecorator,
)
from ecommerce.factories import (
    DigitalOrderFactory,
    OrderFactory,
    PhysicalOrderFactory,
    PreOrderFactory,
    SubscriptionOrderFactory,
)
from ecommerce.notification.order_status import OrderStatus
from ecommerce.notification.order_status_tracker import OrderStatusTracker
from ecommerce.orders.order import OrderRequest
from ecommerce.orders.order_component import OrderComponent
from ecommerce.payment.payment_processor import IPaymentProcessor
from ecommerce.repository.order_repository import OrderRepository


class CheckoutFacade:
    """"Siparişi Tamamla" butonunun arkasındaki tek giriş noktası.

    [Facade] rolü: Facade

    Alt sistemler (Subsystem classes) ve bu sınıfın onları çağırma sırası:
      1. Composite  -> sepetteki ürün/paketleri OrderItem'a çevir
      2. Factory    -> doğru fabrikayla siparişi üret
      3. Decorator  -> seçilen ek hizmetleri ve kuponu sarmala
      4. Adapter    -> IPaymentProcessor ile ödemeyi al
      5. Singleton  -> ödeme başarılıysa OrderRepository'ye kaydet
      6. Observer   -> takipçiyi kur, gözlemcileri bağla, "Sipariş Alındı"

    İstemci bu altı adımı ve sıralarını bilmek zorunda kalmaz; tek bir
    checkout() çağrısı yapar. Alt sistemler gizlenmez: gelişmiş kullanım
    için hâlâ doğrudan kullanılabilirler (Facade bir kısayoldur, duvar değil).
    """

    def __init__(
        self,
        payment_processor: IPaymentProcessor,
        repository: OrderRepository | None = None,
        factories: dict[OrderType, OrderFactory] | None = None,
    ) -> None:
        self._payment = payment_processor
        self._repository = repository or OrderRepository.instance()
        self._factories = factories or {
            OrderType.PHYSICAL: PhysicalOrderFactory(),
            OrderType.DIGITAL: DigitalOrderFactory(),
            OrderType.SUBSCRIPTION: SubscriptionOrderFactory(),
            OrderType.PRE_ORDER: PreOrderFactory(),
        }

    def checkout(self, request: CheckoutRequest) -> CheckoutResult:
        order = self._create_order(request)          # 1 + 2
        order = self._add_services(order, request)   # 3
        payment = self._payment.pay(order.order_id, order.total_cost())  # 4
        if not payment.success:
            return CheckoutResult(success=False, order=order, payment=payment)

        self._repository.save(order)                 # 5
        tracker = OrderStatusTracker(order)          # 6
        for observer in request.observers:
            tracker.attach(observer)
        tracker.change_status(OrderStatus.RECEIVED)
        return CheckoutResult(success=True, order=order, payment=payment, tracker=tracker)

    def _create_order(self, request: CheckoutRequest) -> OrderComponent:
        if not request.cart:
            raise ValueError("Sepet boş.")
        items = [line.product.to_order_item(line.quantity) for line in request.cart]
        order_request = OrderRequest(request.customer_name, items, request.subscription_months)
        return self._factories[request.order_type].place_order(order_request)

    @staticmethod
    def _add_services(order: OrderComponent, request: CheckoutRequest) -> OrderComponent:
        # Sıra sabit ve bilinçli: önce hizmetler, sigorta onları da kapsasın,
        # kupon en sonda toplamdan düşsün.
        if request.gift_note is not None:
            order = GiftWrapDecorator(order, note=request.gift_note)
        if request.express:
            order = ExpressDeliveryDecorator(order)
        if request.insurance:
            order = InsuranceDecorator(order)
        if request.coupon is not None:
            code, discount = request.coupon
            order = CouponDecorator(order, code, discount)
        return order
