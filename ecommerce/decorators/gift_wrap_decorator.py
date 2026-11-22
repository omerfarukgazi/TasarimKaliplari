from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.decorators.order_decorator import OrderDecorator
from ecommerce.orders.order_component import OrderComponent


class GiftWrapDecorator(OrderDecorator):
    """Siparişe hediye paketi ekler.

    [Decorator] rolü: ConcreteDecorator

    İş kuralı: Sabit 29,90 TL. İsteğe bağlı bir not kartı yazılabilir.
    """

    FEE = Money.from_lira(29, 90)

    def __init__(self, order: OrderComponent, note: str = "") -> None:
        super().__init__(order)
        self._require_shippable("Hediye paketi")
        self._note = note

    def description(self) -> str:
        label = "Hediye Paketi"
        if self._note:
            label += f' (not: "{self._note}")'
        return f"{self._order.description()} + {label}"

    def total_cost(self) -> Money:
        return self._order.total_cost() + self.FEE
