from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.decorators.order_decorator import OrderDecorator
from ecommerce.orders.order_component import OrderComponent


class InsuranceDecorator(OrderDecorator):
    """Siparişe kargo sigortası ekler.

    [Decorator] rolü: ConcreteDecorator

    İş kuralı: Sigorta primi, o ana kadar oluşan tutarın %2'sidir; en az
    15 TL alınır.

    Dikkat: Prim sarmalanan tutara bağlı olduğu için bu dekoratörde SIRA
    önemlidir. Insurance(GiftWrap(x)) hediye paketini de sigortalar,
    GiftWrap(Insurance(x)) sigortalamaz.
    """

    RATE_PERCENT = 2
    MINIMUM_FEE = Money.from_lira(15)

    def __init__(self, order: OrderComponent) -> None:
        super().__init__(order)
        self._require_shippable("Kargo sigortası")

    def premium(self) -> Money:
        return max(self._order.total_cost().percent(self.RATE_PERCENT), self.MINIMUM_FEE)

    def description(self) -> str:
        return f"{self._order.description()} + Kargo Sigortası"

    def total_cost(self) -> Money:
        return self._order.total_cost() + self.premium()
