from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.decorators.order_decorator import OrderDecorator
from ecommerce.orders.order_component import OrderComponent


class ExpressDeliveryDecorator(OrderDecorator):
    """Siparişi ekspres teslimata yükseltir.

    [Decorator] rolü: ConcreteDecorator

    İş kuralı: Sabit 99,90 TL, ertesi gün teslimat.
    """

    FEE = Money.from_lira(99, 90)

    def __init__(self, order: OrderComponent) -> None:
        super().__init__(order)
        self._require_shippable("Ekspres teslimat")

    def description(self) -> str:
        return f"{self._order.description()} + Ekspres Teslimat"

    def total_cost(self) -> Money:
        return self._order.total_cost() + self.FEE
