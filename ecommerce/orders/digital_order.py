from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.orders.order import Order


class DigitalOrder(Order):
    """İndirilebilir ürün / lisans siparişi.

    [Factory Method] rolü: ConcreteProduct
    [Decorator]      rolü: ConcreteComponent

    İş kuralı: Kargo yoktur. Satın alınan her adet için bir lisans
    anahtarı üretilir.
    """

    def description(self) -> str:
        return "Dijital Ürün Siparişi"

    def total_cost(self) -> Money:
        return self.subtotal()

    def is_shippable(self) -> bool:
        return False

    def license_keys(self) -> list[str]:
        license_count = sum(item.quantity for item in self.items)
        return [f"LIC-{self.order_id}-{n:02d}" for n in range(1, license_count + 1)]
