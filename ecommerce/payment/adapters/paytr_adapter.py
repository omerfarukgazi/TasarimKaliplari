from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.payment.adaptees.paytr_api import PayTRApi
from ecommerce.payment.payment_processor import IPaymentProcessor, PaymentResult


class PayTRAdapter(IPaymentProcessor):
    """PayTRApi'yi sistemin IPaymentProcessor arayüzüne uyarlar.

    [Adapter] rolü: Adapter (nesne adaptörü)

    PayTRApi'den türemez, onu içinde TUTAR (composition). Böylece adaptör
    sistemimize yalnızca Target arayüzünü gösterir; PayTR'nin kendi
    metotları dışarı sızmaz.

    Yaptığı çeviriler:
      pay(order_id, Money)  ->  odeme_baslat(merchant_oid, kuruş)
      "ORD-0001"            ->  "ORD0001"
      dict sonucu           ->  PaymentResult
    """

    def __init__(self, api: PayTRApi) -> None:
        self._api = api

    @property
    def provider_name(self) -> str:
        return "PayTR"

    def pay(self, order_id: str, amount: Money) -> PaymentResult:
        merchant_oid = "".join(ch for ch in order_id if ch.isalnum())
        response = self._api.odeme_baslat(merchant_oid, amount.kurus)

        if response["status"] == "success":
            return PaymentResult(
                success=True,
                provider=self.provider_name,
                message="Ödeme onaylandı",
                transaction_id=response["trans_id"],
            )
        return PaymentResult(
            success=False,
            provider=self.provider_name,
            message=response.get("failed_reason_msg", "Bilinmeyen hata"),
        )
