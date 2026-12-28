from __future__ import annotations

from abc import ABC, abstractmethod

from ecommerce.core.money import Money
from ecommerce.orders.order import OrderItem


class ProductComponent(ABC):
    """Katalogdaki her şeyin ortak arayüzü: tek ürün de, ürün paketi de.

    [Composite] rolü: Component

    İstemci (sepet, ödeme ekranı, Facade) elindekinin tek bir ürün mü yoksa
    içinde başka paketler de olan büyük bir paket mi olduğunu bilmez;
    hepsine aynı metotlarla davranır: price(), item_count(), lines().
    """

    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Ürün/paket adı boş olamaz.")
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def price(self) -> Money:
        """Müşterinin bu ürün/paket için ödeyeceği birim fiyat."""

    @abstractmethod
    def item_count(self) -> int:
        """İçindeki tekil ürün sayısı (tek ürün için 1)."""

    @abstractmethod
    def lines(self, depth: int = 0) -> list[str]:
        """Ağaç görünümü: her satır bir ürün veya paket, girinti derinliği gösterir."""

    def to_order_item(self, quantity: int = 1) -> OrderItem:
        """Sipariş tarafının bildiği OrderItem'a çevirir.

        Sipariş ve fabrika kodu değişmez: paket, sipariş için tek bir satırdır.
        """
        return OrderItem(self._name, self.price(), quantity)
