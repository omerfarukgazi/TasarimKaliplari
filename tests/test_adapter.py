"""Senaryo testleri: Adapter (farklı ödeme altyapılarının tek arayüze bağlanması)."""

import unittest
from decimal import Decimal

from ecommerce.core import Money
from ecommerce.payment import IPaymentProcessor, PaymentResult, PayoneerAdapter, PayTRAdapter
from ecommerce.payment.adaptees.payoneer_api import PayoneerApi
from ecommerce.payment.adaptees.paytr_api import PayTRApi


class RecordingPayTRApi(PayTRApi):
    """Kendisine gelen çağrıyı kaydeden PayTR simülasyonu."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[tuple[str, int]] = []

    def odeme_baslat(self, merchant_oid, payment_amount, currency="TL"):
        self.calls.append((merchant_oid, payment_amount))
        return super().odeme_baslat(merchant_oid, payment_amount, currency)


class RecordingPayoneerApi(PayoneerApi):
    """Kendisine gelen çağrıyı kaydeden Payoneer simülasyonu."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[tuple[str, float]] = []

    def create_charge(self, reference, amount_usd, memo=""):
        self.calls.append((reference, amount_usd))
        return super().create_charge(reference, amount_usd, memo)


class AdapteeIncompatibilityTests(unittest.TestCase):
    """Adaptör olmadan dış servisler sistemin verisiyle çalışmaz."""

    def test_paytr_sistemin_siparis_numarasini_dogrudan_kabul_etmez(self):
        response = PayTRApi().odeme_baslat("ORD-0001", 28990)
        self.assertEqual(response["status"], "failed")


class PayTRAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.api = RecordingPayTRApi()
        self.processor: IPaymentProcessor = PayTRAdapter(self.api)

    def test_basarili_odeme_ortak_sonuca_cevrilir(self):
        result = self.processor.pay("ORD-0001", Money.from_lira(289, 90))
        self.assertEqual(
            result,
            PaymentResult(True, "PayTR", "Ödeme onaylandı", transaction_id="PTR000001"),
        )

    def test_istek_paytr_bicimine_cevrilir(self):
        self.processor.pay("ORD-0001", Money.from_lira(289, 90))
        # Tire temizlendi, tutar kuruş cinsinden tamsayı oldu.
        self.assertEqual(self.api.calls, [("ORD0001", 28990)])

    def test_limit_asimi_basarisiz_sonuca_cevrilir(self):
        result = self.processor.pay("ORD-0002", Money.from_lira(60_000))
        self.assertFalse(result.success)
        self.assertIsNone(result.transaction_id)
        self.assertEqual(result.message, "Tek işlem limiti aşıldı")


class PayoneerAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.api = RecordingPayoneerApi()
        self.processor: IPaymentProcessor = PayoneerAdapter(self.api, try_per_usd=Decimal("40"))

    def test_tutar_dolara_cevrilerek_gonderilir(self):
        result = self.processor.pay("ORD-0001", Money.from_lira(400))
        self.assertTrue(result.success)
        self.assertEqual(result.transaction_id, "PYN-00001")
        self.assertEqual(self.api.calls, [("ORD-0001", 10.0)])

    def test_kur_cevrimi_sente_yuvarlanir(self):
        adapter = PayoneerAdapter(PayoneerApi(), try_per_usd=Decimal("42.50"))
        self.assertEqual(adapter.to_usd(Money.from_lira(289, 90)), Decimal("6.82"))

    def test_servisin_firlattigi_hata_sonuca_cevrilir(self):
        # 100.000 TL / 40 = 2.500 USD, servisin 2.000 USD sınırını aşar.
        result = self.processor.pay("ORD-0003", Money.from_lira(100_000))
        self.assertFalse(result.success)
        self.assertEqual(result.message, "Tek işlem limiti aşıldı")

    def test_gecersiz_kur_reddedilir(self):
        with self.assertRaises(ValueError):
            PayoneerAdapter(PayoneerApi(), try_per_usd=Decimal("0"))


class ClientTests(unittest.TestCase):
    """İstemci hangi sağlayıcıyla çalıştığını bilmez."""

    @staticmethod
    def charge(processor: IPaymentProcessor) -> PaymentResult:
        return processor.pay("ORD-0001", Money.from_lira(400))

    def test_ayni_istemci_kodu_her_saglayiciyla_calisir(self):
        processors: list[IPaymentProcessor] = [
            PayTRAdapter(PayTRApi()),
            PayoneerAdapter(PayoneerApi(), try_per_usd=Decimal("40")),
        ]
        results = [self.charge(processor) for processor in processors]

        self.assertTrue(all(result.success for result in results))
        self.assertEqual([result.provider for result in results], ["PayTR", "Payoneer"])


if __name__ == "__main__":
    unittest.main()
