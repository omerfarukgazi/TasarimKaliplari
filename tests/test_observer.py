"""Senaryo testleri: Observer (sipariş durumu değişince bildirim tetiklenmesi)."""

import contextlib
import io
import unittest

from ecommerce.notification import (
    EmailNotifier,
    InvalidStatusTransition,
    IOrderObserver,
    OrderStatus,
    OrderStatusEvent,
    OrderStatusTracker,
    PushNotifier,
    SmsNotifier,
)
from tests.helpers import physical_order


class ObserverTestCase(unittest.TestCase):
    """Bildirimlerin ekrana yazdığı çıktıyı test raporundan uzak tutar."""

    def setUp(self) -> None:
        output = contextlib.redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

        self.tracker = OrderStatusTracker(physical_order())
        self.email = EmailNotifier("ayse@example.com")
        self.sms = SmsNotifier("+90 555 000 00 00")
        self.push = PushNotifier("cihaz-42")


class NotificationTests(ObserverTestCase):
    def test_durum_degisince_bagli_gozlemciler_haberdar_olur(self):
        self.tracker.attach(self.email)
        self.tracker.attach(self.push)

        self.tracker.change_status(OrderStatus.RECEIVED)

        self.assertEqual(len(self.email.sent), 1)
        self.assertEqual(len(self.push.sent), 1)
        self.assertIn("ORD-0001", self.email.sent[0])
        self.assertIn("Sipariş Alındı", self.email.sent[0])

    def test_her_gozlemci_olaya_kendi_kuraliyla_tepki_verir(self):
        self.tracker.attach(self.email)
        self.tracker.attach(self.sms)

        for status in OrderStatus:
            self.tracker.change_status(status)

        self.assertEqual(len(self.email.sent), 3)
        self.assertEqual(len(self.sms.sent), 2)  # SMS "Sipariş Alındı"da gönderilmez

    def test_ayrilan_gozlemci_artik_bildirim_almaz(self):
        self.tracker.attach(self.email)
        self.tracker.attach(self.push)
        self.tracker.change_status(OrderStatus.RECEIVED)

        self.tracker.detach(self.push)
        self.tracker.change_status(OrderStatus.SHIPPED)

        self.assertEqual(len(self.email.sent), 2)
        self.assertEqual(len(self.push.sent), 1)

    def test_ayni_gozlemci_iki_kez_eklenirse_tek_bildirim_alir(self):
        self.tracker.attach(self.email)
        self.tracker.attach(self.email)
        self.tracker.change_status(OrderStatus.RECEIVED)
        self.assertEqual(len(self.email.sent), 1)

    def test_olay_eski_ve_yeni_durumu_tasir(self):
        events: list[OrderStatusEvent] = []

        class Recorder(IOrderObserver):
            def update(self, event: OrderStatusEvent) -> None:
                events.append(event)

        self.tracker.attach(Recorder())
        self.tracker.change_status(OrderStatus.RECEIVED)
        self.tracker.change_status(OrderStatus.SHIPPED)

        self.assertIsNone(events[0].old_status)
        self.assertEqual(events[1].old_status, OrderStatus.RECEIVED)
        self.assertEqual(events[1].new_status, OrderStatus.SHIPPED)

    def test_bildirim_sirasinda_kendini_cikaran_gozlemci_digerlerini_bozmaz(self):
        tracker = self.tracker

        class OneShot(IOrderObserver):
            def update(self, event: OrderStatusEvent) -> None:
                tracker.detach(self)

        tracker.attach(OneShot())
        tracker.attach(self.email)
        tracker.change_status(OrderStatus.RECEIVED)

        self.assertEqual(len(self.email.sent), 1)


class StatusFlowTests(ObserverTestCase):
    def test_durum_atlanamaz(self):
        self.tracker.attach(self.email)
        with self.assertRaises(InvalidStatusTransition):
            self.tracker.change_status(OrderStatus.SHIPPED)
        self.assertEqual(self.email.sent, [])  # Geçersiz geçişte bildirim gitmez
        self.assertIsNone(self.tracker.status)

    def test_durum_geri_alinamaz(self):
        self.tracker.change_status(OrderStatus.RECEIVED)
        self.tracker.change_status(OrderStatus.SHIPPED)
        with self.assertRaises(InvalidStatusTransition):
            self.tracker.change_status(OrderStatus.RECEIVED)

    def test_teslim_edilen_siparis_degistirilemez(self):
        for status in OrderStatus:
            self.tracker.change_status(status)
        with self.assertRaises(InvalidStatusTransition):
            self.tracker.change_status(OrderStatus.DELIVERED)


if __name__ == "__main__":
    unittest.main()
