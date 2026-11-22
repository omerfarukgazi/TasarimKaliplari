from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.orders.order import Order


class PreOrder(Order):
    """Henüz stokta olmayan ürün için ön sipariş.

    [Factory Method] rolü: ConcreteProduct
    [Decorator]      rolü: ConcreteComponent

    İş kuralı: Ön siparişlerde kargo ücretsizdir. Sipariş anında tutarın
    %10'u kapora olarak alınır, kalanı ürün kargoya verilirken ödenir.
    """

    DEPOSIT_PERCENT = 10

    def description(self) -> str:
        return "Ön Sipariş"

    def total_cost(self) -> Money:
        return self.subtotal()

    def is_shippable(self) -> bool:
        return True

    def deposit(self) -> Money:
        """Sipariş anında alınan kapora."""
        return self.total_cost().percent(self.DEPOSIT_PERCENT)

    def remaining_balance(self) -> Money:
        """Ürün kargoya verilirken alınacak kalan tutar."""
        return self.total_cost() - self.deposit()
