from __future__ import annotations

from typing import Sequence

from ecommerce.core.money import Money
from ecommerce.orders.order import Order, OrderItem


class SubscriptionOrder(Order):
    """Aylık ücretli abonelik siparişi.

    [Factory Method] rolü: ConcreteProduct
    [Decorator]      rolü: ConcreteComponent

    İş kuralı: Ürün fiyatı aylık ücrettir. Toplam = aylık ücret x ay sayısı.
    12 ay ve üzeri taahhütte %15 indirim uygulanır.
    """

    LONG_TERM_MONTHS = 12
    LONG_TERM_DISCOUNT_PERCENT = 15

    def __init__(
        self, order_id: str, customer_name: str, items: Sequence[OrderItem], months: int
    ) -> None:
        super().__init__(order_id, customer_name, items)
        # Sınıf değişmezi: geçersiz süreyle bir abonelik nesnesi hiç var olamaz.
        if months < 1:
            raise ValueError("Abonelik süresi en az 1 ay olmalıdır.")
        self._months = months

    @property
    def months(self) -> int:
        return self._months

    def description(self) -> str:
        return f"Abonelik Siparişi ({self._months} ay)"

    def total_cost(self) -> Money:
        full_price = self.subtotal() * self._months
        if self._months >= self.LONG_TERM_MONTHS:
            return full_price - full_price.percent(self.LONG_TERM_DISCOUNT_PERCENT)
        return full_price

    def is_shippable(self) -> bool:
        return False
