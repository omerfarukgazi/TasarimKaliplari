from __future__ import annotations

import itertools


class PayTRApi:
    """PayTR benzeri bir ödeme servisinin simülasyonu.

    [Adapter] rolü: Adaptee

    Sistemimizle uyuşmayan yanları:
      * Metot adı ve parametreleri farklıdır (odeme_baslat, merchant_oid).
      * Tutarı Money değil, kuruş cinsinden düz tamsayı olarak ister.
      * Sipariş numarasında yalnızca harf ve rakam kabul eder ("ORD-0001" geçersiz).
      * Sonucu nesne olarak değil sözlük (dict) olarak döndürür; hata
        durumunda istisna fırlatmaz, "status": "failed" yazar.
    """

    TEK_ISLEM_LIMITI_KURUS = 5_000_000  # 50.000 TL

    def __init__(self) -> None:
        self._sayac = itertools.count(1)

    def odeme_baslat(self, merchant_oid: str, payment_amount: int, currency: str = "TL") -> dict:
        if not merchant_oid.isalnum():
            return {
                "status": "failed",
                "failed_reason_msg": "merchant_oid yalnızca harf ve rakam içerebilir",
            }
        if payment_amount > self.TEK_ISLEM_LIMITI_KURUS:
            return {"status": "failed", "failed_reason_msg": "Tek işlem limiti aşıldı"}

        return {
            "status": "success",
            "merchant_oid": merchant_oid,
            "total_amount": payment_amount,
            "currency": currency,
            "trans_id": f"PTR{next(self._sayac):06d}",
        }
