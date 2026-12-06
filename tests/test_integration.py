"""Uçtan uca senaryo: dört kalıp tek bir sipariş akışında birlikte çalışır."""

import contextlib
import io
import unittest
from decimal import Decimal

from ecommerce.core import IdGenerator, Money
from ecommerce.decorators import ExpressDeliveryDecorator, GiftWrapDecorator
from ecommerce.factories import PhysicalOrderFactory
from ecommerce.notification import EmailNotifier, OrderStatus, OrderStatusTracker, SmsNotifier
from ecommerce.payment import PayoneerAdapter, PayTRAdapter
from ecommerce.payment.adaptees.payoneer_api import PayoneerApi
from ecommerce.payment.adaptees.paytr_api import PayTRApi
from tests.helpers import small_cart


class EndToEndTests(unittest.TestCase):
    def test_siparis_olustur_sarmala_ode_ve_takip_et(self):
        # 1) Factory Method: sipariş üretilir
        order = PhysicalOrderFactory(IdGenerator()).place_order(small_cart())

        # 2) Decorator: ek hizmetler eklenir
        order = ExpressDeliveryDecorator(GiftWrapDecorator(order))
        self.assertEqual(order.total_cost(), Money.from_lira(419, 70))  # 289,90 + 29,90 + 99,90

        # 3) Adapter: sarmalanmış siparişin tutarı iki farklı sağlayıcıdan da çekilebilir
        paytr_result = PayTRAdapter(PayTRApi()).pay(order.order_id, order.total_cost())
        payoneer_result = PayoneerAdapter(PayoneerApi(), Decimal("40")).pay(
            order.order_id, order.total_cost()
        )
        self.assertTrue(paytr_result.success)
        self.assertTrue(payoneer_result.success)

        # 4) Observer: sarmalanmış sipariş takip edilir, bildirimler tetiklenir
        tracker = OrderStatusTracker(order)
        email, sms = EmailNotifier("ayse@example.com"), SmsNotifier("+90 555 000 00 00")
        tracker.attach(email)
        tracker.attach(sms)

        with contextlib.redirect_stdout(io.StringIO()):
            for status in OrderStatus:
                tracker.change_status(status)

        self.assertEqual(tracker.status, OrderStatus.DELIVERED)
        self.assertEqual(len(email.sent), 3)
        self.assertEqual(len(sms.sent), 2)
        self.assertIn("ORD-0001", sms.sent[-1])


if __name__ == "__main__":
    unittest.main()
