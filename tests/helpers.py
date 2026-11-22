"""Testlerin ortak kullandığı örnek veriler."""

from ecommerce.core import IdGenerator, Money
from ecommerce.factories import PhysicalOrderFactory
from ecommerce.orders import OrderItem, OrderRequest


def small_cart() -> OrderRequest:
    """2 x 120 TL = 240 TL (ücretsiz kargo sınırının altında)."""
    return OrderRequest("Ayşe Yılmaz", [OrderItem("Tasarım Kalıpları Kitabı", Money.from_lira(120), 2)])


def big_cart() -> OrderRequest:
    """1 x 2000 TL (ücretsiz kargo sınırının üstünde)."""
    return OrderRequest("Mehmet Kaya", [OrderItem("Akıllı Saat", Money.from_lira(2000), 1)])


def physical_order(request: OrderRequest | None = None):
    """Numarası her zaman ORD-0001 olan bir fiziksel sipariş."""
    return PhysicalOrderFactory(IdGenerator()).place_order(request or small_cart())
