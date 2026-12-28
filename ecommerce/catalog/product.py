from __future__ import annotations

from ecommerce.catalog.product_component import ProductComponent
from ecommerce.core.money import Money


class Product(ProductComponent):
    """Tek bir satış ürünü (ör. "Mekanik Klavye").

    [Composite] rolü: Leaf

    Çocuğu yoktur; fiyatını doğrudan kendisi bilir.
    """

    def __init__(self, name: str, unit_price: Money) -> None:
        super().__init__(name)
        if unit_price.kurus <= 0:
            raise ValueError(f"Ürün fiyatı pozitif olmalıdır: {name}")
        self._unit_price = unit_price

    def price(self) -> Money:
        return self._unit_price

    def item_count(self) -> int:
        return 1

    def lines(self, depth: int = 0) -> list[str]:
        return [f"{'  ' * depth}- {self._name}: {self._unit_price}"]
