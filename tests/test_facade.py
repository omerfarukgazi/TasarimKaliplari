"""Senaryo testleri: Facade (tek çağrıyla ödeme akışı)."""

import unittest

from ecommerce.catalog import Product, ProductBundle
from ecommerce.checkout import CartLine, CheckoutFacade, CheckoutRequest, OrderType
from ecommerce.core import IdGenerator, Money
from ecommerce.factories import (
    DigitalOrderFactory,
    PhysicalOrderFactory,
    PreOrderFactory,
    SubscriptionOrderFactory,
)
from ecommerce.notification import EmailNotifier, OrderStatus, SmsNotifier
from ecommerce.payment import PayTRAdapter
from ecommerce.payment.adaptees.paytr_api import PayTRApi
from ecommerce.repository import OrderRepository


def make_facade() -> CheckoutFacade:
    ids = IdGenerator()
    return CheckoutFacade(
        PayTRAdapter(PayTRApi()),
        factories={
            OrderType.PHYSICAL: PhysicalOrderFactory(ids),
            OrderType.DIGITAL: DigitalOrderFactory(ids),
            OrderType.SUBSCRIPTION: SubscriptionOrderFactory(ids),
            OrderType.PRE_ORDER: PreOrderFactory(ids),
        },
    )


BOOK = Product("Tasarım Kalıpları Kitabı", Money.from_lira(120))


class FacadeTestCase(unittest.TestCase):
    def setUp(self) -> None:
        OrderRepository.instance().clear()
        self.addCleanup(OrderRepository.instance().clear)
        self.facade = make_facade()


class HappyPathTests(FacadeTestCase):
    def test_tek_cagri_siparisi_uretir_oder_kaydeder_ve_bildirir(self):
        email = EmailNotifier("ayse@example.com")
        result = self.facade.checkout(
            CheckoutRequest("Ayşe Yılmaz", (CartLine(BOOK, 2),), observers=(email,))
        )
        self.assertTrue(result.success)
        self.assertEqual(result.order.order_id, "ORD-0001")
        # 2 x 120 = 240 + 49,90 kargo
        self.assertEqual(result.order.total_cost(), Money.from_lira(289, 90))
        self.assertTrue(result.payment.transaction_id.startswith("PTR"))
        self.assertTrue(OrderRepository.instance().contains("ORD-0001"))
        self.assertIs(result.tracker.status, OrderStatus.RECEIVED)
        self.assertEqual(len(email.sent), 1)

    def test_ek_hizmetler_ve_kupon_dogru_sirada_uygulanir(self):
        result = self.facade.checkout(
            CheckoutRequest(
                "Ayşe Yılmaz",
                (CartLine(BOOK, 2),),
                gift_note="İyi okumalar",
                express=True,
                insurance=True,
                coupon=("KITAP20", Money.from_lira(20)),
            )
        )
        description = result.order.description()
        self.assertLess(description.index("Hediye"), description.index("Ekspres"))
        self.assertLess(description.index("Sigorta"), description.index("Kupon"))
        # 289,90 + 29,90 + 99,90 = 419,70 ; sigorta max(%2=8,39 ; 15) = 15 ; -20 kupon
        self.assertEqual(result.order.total_cost(), Money.from_lira(414, 70))

    def test_paket_urun_sepete_tek_satir_olarak_girer(self):
        bundle = ProductBundle("Kitap Seti", discount_percent=10).add(BOOK).add(BOOK)
        result = self.facade.checkout(CheckoutRequest("Ali Veli", (CartLine(bundle),)))
        # 240 - %10 = 216 + 49,90 kargo
        self.assertEqual(result.order.total_cost(), Money.from_lira(265, 90))

    def test_dijital_siparis_turu_secilebilir(self):
        license_ = Product("Antivirüs Lisansı", Money.from_lira(349, 90))
        result = self.facade.checkout(
            CheckoutRequest("Mehmet Kaya", (CartLine(license_),), order_type=OrderType.DIGITAL)
        )
        self.assertFalse(result.order.is_shippable())
        self.assertEqual(result.order.total_cost(), Money.from_lira(349, 90))


class FailureTests(FacadeTestCase):
    def test_odeme_reddedilirse_siparis_kaydedilmez_bildirim_gitmez(self):
        server = Product("Sunucu", Money.from_lira(120_000))
        sms = SmsNotifier("+90 555 000 00 00")
        email = EmailNotifier("kurumsal@example.com")
        result = self.facade.checkout(
            CheckoutRequest("Kurumsal Müşteri", (CartLine(server),), observers=(sms, email))
        )
        self.assertFalse(result.success)
        self.assertEqual(result.message, "Tek işlem limiti aşıldı")
        self.assertIsNone(result.tracker)
        self.assertEqual(OrderRepository.instance().count(), 0)
        self.assertEqual(email.sent, [])

    def test_bos_sepet_reddedilir(self):
        with self.assertRaises(ValueError):
            self.facade.checkout(CheckoutRequest("Ayşe", ()))

    def test_dijital_siparise_kargo_hizmeti_istenirse_alt_sistemin_hatasi_iletilir(self):
        license_ = Product("Lisans", Money.from_lira(100))
        with self.assertRaises(ValueError):
            self.facade.checkout(
                CheckoutRequest(
                    "Ayşe", (CartLine(license_),), order_type=OrderType.DIGITAL, express=True
                )
            )
        self.assertEqual(OrderRepository.instance().count(), 0)


class SubsystemStillUsableTests(FacadeTestCase):
    def test_facade_alt_sistemleri_gizlemez_dogrudan_kullanim_devam_eder(self):
        result = self.facade.checkout(CheckoutRequest("Ayşe", (CartLine(BOOK),)))
        # Facade sonrası Observer takipçisi doğrudan kullanılabilir
        result.tracker.change_status(OrderStatus.SHIPPED)
        self.assertIs(result.tracker.status, OrderStatus.SHIPPED)
        # Singleton depo da doğrudan okunabilir
        self.assertIs(OrderRepository.instance().get(result.order.order_id), result.order)


if __name__ == "__main__":
    unittest.main()
