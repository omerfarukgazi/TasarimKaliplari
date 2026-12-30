from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from ecommerce.catalog.product_component import ProductComponent
from ecommerce.core.money import Money
from ecommerce.notification.order_observer import IOrderObserver
from ecommerce.notification.order_status_tracker import OrderStatusTracker
from ecommerce.orders.order_component import OrderComponent
from ecommerce.payment.payment_processor import PaymentResult


class OrderType(Enum):
    PHYSICAL = "physical"
    DIGITAL = "digital"
    SUBSCRIPTION = "subscription"
    PRE_ORDER = "pre_order"


@dataclass(frozen=True)
class CartLine:
    """Sepette bir satır: ürün veya paket + adet."""

    product: ProductComponent
    quantity: int = 1


@dataclass(frozen=True)
class CheckoutRequest:
    """Müşterinin ödeme ekranında seçtiği her şey, tek bir nesnede."""

    customer_name: str
    cart: tuple[CartLine, ...]
    order_type: OrderType = OrderType.PHYSICAL
    subscription_months: int = 1
    gift_note: str | None = None  # None: hediye paketi yok, "" : notsuz paket
    express: bool = False
    insurance: bool = False
    coupon: tuple[str, Money] | None = None
    observers: tuple[IOrderObserver, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class CheckoutResult:
    """Facade'ın istemciye döndürdüğü özet. Başarısızsa order kaydedilmemiştir."""

    success: bool
    order: OrderComponent
    payment: PaymentResult
    tracker: OrderStatusTracker | None = None

    @property
    def message(self) -> str:
        return self.payment.message
