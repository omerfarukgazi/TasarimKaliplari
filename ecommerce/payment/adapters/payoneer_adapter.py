from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from ecommerce.core.money import Money
from ecommerce.payment.adaptees.payoneer_api import PayoneerApi, PayoneerError
from ecommerce.payment.payment_processor import IPaymentProcessor, PaymentResult


class PayoneerAdapter(IPaymentProcessor):
    """PayoneerApi'yi sistemin IPaymentProcessor arayüzüne uyarlar.

    [Adapter] rolü: Adapter (nesne adaptörü)

    Yaptığı çeviriler:
      pay(order_id, Money)  ->  create_charge(reference, dolar)
      TL                    ->  USD (verilen kura göre)
      PayoneerError         ->  success=False olan PaymentResult
      PayoneerCharge        ->  success=True olan PaymentResult

    Kur dışarıdan verilir: adaptörün işi çevirmektir, güncel kuru bulmak
    başka bir sınıfın sorumluluğudur (Single Responsibility).
    """

    _ERROR_MESSAGES = {
        "INVALID_AMOUNT": "Geçersiz tutar",
        "AMOUNT_LIMIT_EXCEEDED": "Tek işlem limiti aşıldı",
    }

    def __init__(self, api: PayoneerApi, try_per_usd: Decimal) -> None:
        if try_per_usd <= 0:
            raise ValueError("Kur pozitif olmalıdır.")
        self._api = api
        self._try_per_usd = try_per_usd

    @property
    def provider_name(self) -> str:
        return "Payoneer"

    def to_usd(self, amount: Money) -> Decimal:
        lira = Decimal(amount.kurus) / 100
        return (lira / self._try_per_usd).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def pay(self, order_id: str, amount: Money) -> PaymentResult:
        amount_usd = self.to_usd(amount)
        try:
            charge = self._api.create_charge(order_id, float(amount_usd), memo=str(amount))
        except PayoneerError as error:
            code = str(error)
            return PaymentResult(
                success=False,
                provider=self.provider_name,
                message=self._ERROR_MESSAGES.get(code, code),
            )
        return PaymentResult(
            success=True,
            provider=self.provider_name,
            message=f"Ödeme onaylandı ({amount_usd} USD)",
            transaction_id=charge.charge_id,
        )
