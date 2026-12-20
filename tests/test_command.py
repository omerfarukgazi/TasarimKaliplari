"""Senaryo testleri: Command (geri alınabilir sipariş işlemleri)."""

import unittest

from ecommerce.commands import (
    AddServiceCommand,
    ApplyCouponCommand,
    CommandHistory,
    OrderCommand,
    OrderSession,
    SaveOrderCommand,
)
from ecommerce.core import Money
from ecommerce.decorators import ExpressDeliveryDecorator, GiftWrapDecorator
from ecommerce.factories import DigitalOrderFactory
from ecommerce.repository import OrderRepository
from tests.helpers import physical_order, small_cart


def gift_wrap(session: OrderSession) -> AddServiceCommand:
    return AddServiceCommand(session, "Hediye paketi", GiftWrapDecorator)


def express(session: OrderSession) -> AddServiceCommand:
    return AddServiceCommand(session, "Ekspres teslimat", ExpressDeliveryDecorator)


class CommandTestCase(unittest.TestCase):
    def setUp(self) -> None:
        OrderRepository.instance().clear()
        self.addCleanup(OrderRepository.instance().clear)
        self.session = OrderSession(physical_order())  # 289,90 TL
        self.history = CommandHistory()


class ExecuteAndUndoTests(CommandTestCase):
    def test_komut_calisinca_siparis_degisir(self):
        self.history.run(gift_wrap(self.session))
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(319, 80))

    def test_geri_alinca_onceki_haline_doner(self):
        self.history.run(gift_wrap(self.session))
        self.assertTrue(self.history.undo())
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(289, 90))

    def test_birden_fazla_islem_sondan_basa_geri_alinir(self):
        self.history.run(gift_wrap(self.session))
        self.history.run(express(self.session))
        self.history.run(ApplyCouponCommand(self.session, "YILBASI50", Money.from_lira(50)))
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(369, 70))

        self.history.undo()  # kupon geri alındı
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(419, 70))
        self.history.undo()  # ekspres geri alındı
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(319, 80))

    def test_geri_alinacak_islem_yoksa_false_doner(self):
        self.assertFalse(self.history.undo())
        self.assertFalse(self.history.redo())

    def test_calistirilmamis_komut_geri_alinamaz(self):
        with self.assertRaises(RuntimeError):
            gift_wrap(self.session).undo()


class RedoAndHistoryTests(CommandTestCase):
    def test_geri_alinan_islem_yinelenebilir(self):
        self.history.run(gift_wrap(self.session))
        self.history.undo()
        self.assertTrue(self.history.redo())
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(319, 80))

    def test_yeni_islem_yineleme_listesini_temizler(self):
        self.history.run(gift_wrap(self.session))
        self.history.undo()
        self.history.run(express(self.session))
        self.assertFalse(self.history.redo())

    def test_islem_gecmisi_okunabilir(self):
        self.history.run(gift_wrap(self.session))
        self.history.run(ApplyCouponCommand(self.session, "HOSGELDIN", Money.from_lira(20)))
        self.assertEqual(
            self.history.labels,
            ["Ek hizmet: Hediye paketi", "Kupon: HOSGELDIN (-20,00 TL)"],
        )


class CouponTests(CommandTestCase):
    def test_kupon_dijital_siparise_de_uygulanir(self):
        session = OrderSession(DigitalOrderFactory().place_order(small_cart()))  # 240 TL
        self.history.run(ApplyCouponCommand(session, "OGRENCI", Money.from_lira(40)))
        self.assertEqual(session.order.total_cost(), Money.from_lira(200))

    def test_kupon_tutari_siparisten_buyukse_toplam_sifir_olur(self):
        self.history.run(ApplyCouponCommand(self.session, "DEV", Money.from_lira(1000)))
        self.assertEqual(self.session.order.total_cost(), Money.zero())

    def test_gecersiz_kupon_tutari_reddedilir_ve_siparis_degismez(self):
        with self.assertRaises(ValueError):
            self.history.run(ApplyCouponCommand(self.session, "HATA", Money.zero()))
        self.assertEqual(self.session.order.total_cost(), Money.from_lira(289, 90))
        self.assertEqual(self.history.labels, [])


class SaveCommandTests(CommandTestCase):
    """Command ve Singleton birlikte: kaydetme de geri alınabilir bir işlemdir."""

    def test_kaydet_komutu_siparisi_tek_depoya_yazar(self):
        self.history.run(gift_wrap(self.session))
        self.history.run(SaveOrderCommand(self.session))
        stored = OrderRepository.instance().get(self.session.order.order_id)
        self.assertEqual(stored.total_cost(), Money.from_lira(319, 80))

    def test_ilk_kaydi_geri_almak_siparisi_depodan_siler(self):
        self.history.run(SaveOrderCommand(self.session))
        self.history.undo()
        self.assertFalse(OrderRepository.instance().contains(self.session.order.order_id))

    def test_ikinci_kaydi_geri_almak_onceki_kaydi_geri_getirir(self):
        self.history.run(SaveOrderCommand(self.session))
        self.history.run(gift_wrap(self.session))
        self.history.run(SaveOrderCommand(self.session))

        self.history.undo()  # ikinci kayıt geri alındı
        stored = OrderRepository.instance().get(self.session.order.order_id)
        self.assertEqual(stored.total_cost(), Money.from_lira(289, 90))


class OpenClosedTests(CommandTestCase):
    def test_yeni_islem_turu_invoker_degismeden_eklenir(self):
        log: list[str] = []

        class NoteCommand(OrderCommand):
            label = "Not ekle"

            def execute(self) -> None:
                log.append("not eklendi")

            def undo(self) -> None:
                log.append("not silindi")

        self.history.run(NoteCommand())
        self.history.undo()
        self.assertEqual(log, ["not eklendi", "not silindi"])


if __name__ == "__main__":
    unittest.main()
