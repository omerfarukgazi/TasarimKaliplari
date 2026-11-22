from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.orders.order import Order


class PhysicalOrder(Order):
    """Kargoyla gönderilen fiziksel ürün siparişi.

    [Factory Method] rolü: ConcreteProduct
    [Decorator]      rolü: ConcreteComponent

    İş kuralı: 500 TL ve üzeri siparişte kargo ücretsiz, altında 49,90 TL.
    """

    SHIPPING_FEE = Money.from_lira(49, 90)
    FREE_SHIPPING_THRESHOLD = Money.from_lira(500)

    def description(self) -> str:
        return "Fiziksel Ürün Siparişi"

    def shipping_fee(self) -> Money:
        if self.subtotal() >= self.FREE_SHIPPING_THRESHOLD:
            return Money.zero()
        return self.SHIPPING_FEE

    def total_cost(self) -> Money:
        return self.subtotal() + self.shipping_fee()

    def is_shippable(self) -> bool:
        return True
