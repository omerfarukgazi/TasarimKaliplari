from __future__ import annotations

from ecommerce.catalog.product_component import ProductComponent
from ecommerce.core.money import Money


class ProductBundle(ProductComponent):
    """Birden çok ürünü (ve başka paketleri) bir arada satan paket.

    [Composite] rolü: Composite

    Çocuklarını ProductComponent olarak tutar; yani bir paketin içine hem
    tek ürün hem de başka bir paket konabilir (ağaç yapısı). price() gibi
    işlemler çocuklara özyinelemeli (recursive) olarak devredilir.

    İş kuralı: Paket fiyatı = çocukların fiyat toplamı - paket indirimi (%).
    İç içe paketlerde her paket kendi indirimini kendi toplamına uygular.
    """

    def __init__(self, name: str, discount_percent: int = 0) -> None:
        super().__init__(name)
        if not 0 <= discount_percent < 100:
            raise ValueError("Paket indirimi 0 ile 99 arasında olmalıdır.")
        self._discount_percent = discount_percent
        self._children: list[ProductComponent] = []

    @property
    def discount_percent(self) -> int:
        return self._discount_percent

    @property
    def children(self) -> tuple[ProductComponent, ...]:
        return tuple(self._children)  # Dışarıdan liste değiştirilemesin

    def add(self, component: ProductComponent) -> ProductBundle:
        """Pakete ürün veya paket ekler. Zincirleme kullanım için kendini döndürür."""
        if component is self or (
            isinstance(component, ProductBundle) and component._contains(self)
        ):
            raise ValueError("Bir paket kendi içine eklenemez (döngü oluşur).")
        self._children.append(component)
        return self

    def remove(self, component: ProductComponent) -> None:
        self._children.remove(component)

    def list_price(self) -> Money:
        """İndirimsiz toplam: çocukların fiyatlarının toplamı."""
        total = Money.zero()
        for child in self._children:
            total += child.price()
        return total

    def price(self) -> Money:
        if not self._children:
            raise ValueError(f"Boş paket satılamaz: {self.name}")
        full = self.list_price()
        return full - full.percent(self._discount_percent)

    def item_count(self) -> int:
        return sum(child.item_count() for child in self._children)

    def lines(self, depth: int = 0) -> list[str]:
        indent = "  " * depth
        label = f" (%{self._discount_percent} paket indirimi)" if self._discount_percent else ""
        result = [f"{indent}+ {self.name}{label}: {self.price()}"]
        for child in self._children:
            result.extend(child.lines(depth + 1))
        return result

    def _contains(self, target: ProductComponent) -> bool:
        for child in self._children:
            if child is target:
                return True
            if isinstance(child, ProductBundle) and child._contains(target):
                return True
        return False
