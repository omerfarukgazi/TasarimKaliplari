"""Senaryo testleri: Factory Method (sipariş türlerinin üretilmesi)."""

import unittest

from ecommerce.core import IdGenerator, Money
from ecommerce.factories import (
    DigitalOrderFactory,
    OrderFactory,
    PhysicalOrderFactory,
    PreOrderFactory,
    SubscriptionOrderFactory,
)
from ecommerce.orders import (
    DigitalOrder,
    Order,
    OrderItem,
    OrderRequest,
    PhysicalOrder,
    PreOrder,
    SubscriptionOrder,
)
from tests.helpers import big_cart, small_cart


class MoneyTests(unittest.TestCase):
    def test_kurus_toplami_tam_cikar(self):
        # Float ile 0.1 + 0.2 == 0.3 False döner; Money ile sorun yok.
        self.assertEqual(Money(10) + Money(20), Money(30))

    def test_bicimlendirme(self):
        self.assertEqual(str(Money.from_lira(289, 90)), "289,90 TL")
        self.assertEqual(str(Money.from_lira(5)), "5,00 TL")

    def test_yuzde_en_yakin_kurusa_yuvarlanir(self):
        self.assertEqual(Money.from_lira(289, 90).percent(2), Money(580))


class ConcreteCreatorTests(unittest.TestCase):
    """Her fabrika kendi somut ürününü üretir."""

    def test_fiziksel_fabrika_fiziksel_siparis_uretir(self):
        order = PhysicalOrderFactory().place_order(small_cart())
        self.assertIsInstance(order, PhysicalOrder)
        self.assertTrue(order.is_shippable())

    def test_fiziksel_sipariste_500_tl_alti_kargo_ucretlidir(self):
        order = PhysicalOrderFactory().place_order(small_cart())
        self.assertEqual(order.total_cost(), Money.from_lira(289, 90))  # 240 + 49,90

    def test_fiziksel_sipariste_500_tl_ustu_kargo_ucretsizdir(self):
        order = PhysicalOrderFactory().place_order(big_cart())
        self.assertEqual(order.total_cost(), Money.from_lira(2000))

    def test_dijital_fabrika_kargosuz_siparis_ve_lisans_uretir(self):
        order = DigitalOrderFactory(IdGenerator()).place_order(small_cart())
        self.assertIsInstance(order, DigitalOrder)
        self.assertFalse(order.is_shippable())
        self.assertEqual(order.total_cost(), Money.from_lira(240))
        self.assertEqual(order.license_keys(), ["LIC-ORD-0001-01", "LIC-ORD-0001-02"])

    def test_abonelik_ay_sayisiyla_carpilir(self):
        request = OrderRequest(
            "Zeynep Demir", [OrderItem("Müzik Paketi", Money.from_lira(100))], subscription_months=3
        )
        order = SubscriptionOrderFactory().place_order(request)
        self.assertIsInstance(order, SubscriptionOrder)
        self.assertEqual(order.total_cost(), Money.from_lira(300))

    def test_12_aylik_abonelikte_yuzde_15_indirim_uygulanir(self):
        request = OrderRequest(
            "Zeynep Demir", [OrderItem("Müzik Paketi", Money.from_lira(100))], subscription_months=12
        )
        order = SubscriptionOrderFactory().place_order(request)
        self.assertEqual(order.total_cost(), Money.from_lira(1020))  # 1200 - 180


class ClientTests(unittest.TestCase):
    """İstemci yalnızca soyutlamaları (OrderFactory, Order) tanır."""

    def test_ayni_istemci_kodu_her_fabrikayla_calisir(self):
        factories: list[OrderFactory] = [
            PhysicalOrderFactory(),
            DigitalOrderFactory(),
            SubscriptionOrderFactory(),
        ]
        orders = [factory.place_order(small_cart()) for factory in factories]

        for order in orders:
            self.assertIsInstance(order, Order)
        self.assertEqual(len({type(order) for order in orders}), 3)

    def test_farkli_fabrikalarin_siparis_numaralari_cakismaz(self):
        first = PhysicalOrderFactory().place_order(small_cart())
        second = DigitalOrderFactory().place_order(small_cart())
        self.assertNotEqual(first.order_id, second.order_id)

    def test_soyut_fabrikadan_nesne_olusturulamaz(self):
        with self.assertRaises(TypeError):
            OrderFactory()  # type: ignore[abstract]


class ValidationTests(unittest.TestCase):
    """Ortak doğrulama Creator'da bir kez yazılır, bütün türler için geçerlidir."""

    def test_bos_sepet_reddedilir(self):
        with self.assertRaises(ValueError):
            PhysicalOrderFactory().place_order(OrderRequest("Ali", []))

    def test_bos_musteri_adi_reddedilir(self):
        with self.assertRaises(ValueError):
            DigitalOrderFactory().place_order(OrderRequest("  ", small_cart().items))

    def test_sifir_adet_reddedilir(self):
        request = OrderRequest("Ali", [OrderItem("Kalem", Money.from_lira(5), 0)])
        with self.assertRaises(ValueError):
            PhysicalOrderFactory().place_order(request)

    def test_sifir_aylik_abonelik_reddedilir(self):
        request = OrderRequest("Ali", small_cart().items, subscription_months=0)
        with self.assertRaises(ValueError):
            SubscriptionOrderFactory().place_order(request)


class PreOrderTests(unittest.TestCase):
    """Sonradan eklenen sipariş türü: mevcut sınıflar değiştirilmeden eklendi."""

    def test_on_siparis_fabrikasi_on_siparis_uretir(self):
        order = PreOrderFactory().place_order(small_cart())
        self.assertIsInstance(order, PreOrder)
        self.assertEqual(order.description(), "Ön Sipariş")

    def test_on_sipariste_kargo_ucretsizdir(self):
        order = PreOrderFactory().place_order(small_cart())
        self.assertEqual(order.total_cost(), Money.from_lira(240))

    def test_kapora_yuzde_on_kalan_tutar_dogru_hesaplanir(self):
        order = PreOrderFactory().place_order(small_cart())
        self.assertEqual(order.deposit(), Money.from_lira(24))
        self.assertEqual(order.remaining_balance(), Money.from_lira(216))

    def test_on_siparis_de_ortak_dogrulamadan_gecer(self):
        with self.assertRaises(ValueError):
            PreOrderFactory().place_order(OrderRequest("Ali", []))


if __name__ == "__main__":
    unittest.main()
