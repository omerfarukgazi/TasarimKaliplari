from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Money:
    """Para tutarı için değer nesnesi (Value Object). Bir GoF kalıbı değildir.

    Tutar float yerine KURUŞ cinsinden tamsayı tutulur. Float ile
    0.1 + 0.2 == 0.3 karşılaştırması False döner; para hesabında bu kabul
    edilemez.

    frozen=True: nesne oluşturulduktan sonra değiştirilemez. Toplama gibi
    işlemler mevcut nesneyi bozmaz, yeni bir Money döndürür.
    """

    kurus: int

    @staticmethod
    def from_lira(lira: int, kurus: int = 0) -> Money:
        return Money(lira * 100 + kurus)

    @staticmethod
    def zero() -> Money:
        return Money(0)

    def __add__(self, other: Money) -> Money:
        return Money(self.kurus + other.kurus)

    def __sub__(self, other: Money) -> Money:
        return Money(self.kurus - other.kurus)

    def __mul__(self, factor: int) -> Money:
        return Money(self.kurus * factor)

    def percent(self, rate: int) -> Money:
        """Tutarın yüzde `rate` kadarını döndürür, en yakın kuruşa yuvarlar."""
        return Money((self.kurus * rate + 50) // 100)

    def __str__(self) -> str:
        sign = "-" if self.kurus < 0 else ""
        lira, kurus = divmod(abs(self.kurus), 100)
        return f"{sign}{lira},{kurus:02d} TL"
