from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from ecommerce.core.money import Money
from ecommerce.orders.order_component import OrderComponent


@dataclass(frozen=True)
class OrderItem:
    """Sepetteki tek bir ürün satırı."""

    product_name: str
    unit_price: Money
    quantity: int = 1

    def line_total(self) -> Money:
        return self.unit_price * self.quantity


@dataclass(frozen=True)
class OrderRequest:
    """Müşterinin "Siparişi Tamamla" dediği andaki talep verisi.

    Fabrikalar bu veriden somut sipariş nesnesi üretir.
    """

    customer_name: str
    items: Sequence[OrderItem]
    subscription_months: int = 1  # Yalnızca abonelik siparişinde kullanılır


class Order(OrderComponent):
    """Bütün sipariş türlerinin soyut taban sınıfı.

    [Factory Method] rolü: Product (Abstract Product)
        Fabrikaların ürettiği soyut ürün. İstemci somut sınıfı bilmez.

    Ortak veriyi (numara, müşteri, ürünler) burada tutarız; fiyatlandırma
    kuralı türden türe değiştiği için description() ve total_cost()
    alt sınıflara bırakılmıştır.
    """

    def __init__(self, order_id: str, customer_name: str, items: Sequence[OrderItem]) -> None:
        self._order_id = order_id
        self._customer_name = customer_name
        self._items = tuple(items)  # Dışarıdaki liste değişse de sipariş etkilenmez

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def customer_name(self) -> str:
        return self._customer_name

    @property
    def items(self) -> tuple[OrderItem, ...]:
        return self._items

    def subtotal(self) -> Money:
        """Ürünlerin toplamı (kargo, indirim vb. hariç)."""
        total = Money.zero()
        for item in self._items:
            total += item.line_total()
        return total
