from __future__ import annotations

import itertools
from dataclasses import dataclass


class PayoneerError(Exception):
    """Simüle edilen Payoneer servisinin fırlattığı hata."""


@dataclass(frozen=True)
class PayoneerCharge:
    charge_id: str
    reference: str
    amount_usd: float
    state: str


class PayoneerApi:
    """Payoneer benzeri bir ödeme servisinin simülasyonu.

    [Adapter] rolü: Adaptee

    Sistemimizle uyuşmayan yanları:
      * Metot adı farklıdır (create_charge).
      * Tutarı TL değil ABD doları olarak, ondalıklı sayıyla ister.
      * Başarıyı PayoneerCharge nesnesiyle, başarısızlığı PayoneerError
        istisnasıyla bildirir (PayTR'nin tam tersi bir yaklaşım).
    """

    MAX_CHARGE_USD = 2_000.00

    def __init__(self) -> None:
        self._counter = itertools.count(1)

    def create_charge(self, reference: str, amount_usd: float, memo: str = "") -> PayoneerCharge:
        if amount_usd <= 0:
            raise PayoneerError("INVALID_AMOUNT")
        if amount_usd > self.MAX_CHARGE_USD:
            raise PayoneerError("AMOUNT_LIMIT_EXCEEDED")

        return PayoneerCharge(
            charge_id=f"PYN-{next(self._counter):05d}",
            reference=reference,
            amount_usd=amount_usd,
            state="COMPLETED",
        )
