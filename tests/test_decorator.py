"""Senaryo testleri: Decorator (siparişe çalışma anında ek hizmet eklenmesi)."""

import unittest

from ecommerce.core import Money
from ecommerce.decorators import (
    ExpressDeliveryDecorator,
    GiftWrapDecorator,
    InsuranceDecorator,
    OrderDecorator,
)
from ecommerce.factories import DigitalOrderFactory, PreOrderFactory
from ecommerce.orders import OrderComponent
from tests.helpers import big_cart, physical_order, small_cart


class SingleDecoratorTests(unittest.TestCase):
    def test_hediye_paketi_ucret_ve_aciklama_ekler(self):
        order = GiftWrapDecorator(physical_order(), note="İyi ki doğdun")
        self.assertEqual(order.total_cost(), Money.from_lira(319, 80))  # 289,90 + 29,90
        self.assertEqual(
            order.description(),
            'Fiziksel Ürün Siparişi + Hediye Paketi (not: "İyi ki doğdun")',
        )

    def test_ekspres_teslimat_ucret_ekler(self):
        order = ExpressDeliveryDecorator(physical_order())
        self.assertEqual(order.total_cost(), Money.from_lira(389, 80))  # 289,90 + 99,90

    def test_sigorta_tutarin_yuzde_ikisini_ekler(self):
        order = InsuranceDecorator(physical_order(big_cart()))
        self.assertEqual(order.total_cost(), Money.from_lira(2040))  # 2000 + 40

    def test_sigorta_en_az_15_tl_alir(self):
        order = InsuranceDecorator(physical_order())  # 289,90'ın %2'si 5,80 eder
        self.assertEqual(order.total_cost(), Money.from_lira(304, 90))  # 289,90 + 15


class StackingTests(unittest.TestCase):
    """Dekoratörler üst üste sarmalanabilir."""

    def test_uc_hizmet_birlikte_eklenir(self):
        order = ExpressDeliveryDecorator(InsuranceDecorator(GiftWrapDecorator(physical_order())))
        # 289,90 + 29,90 = 319,80 ; sigorta: max(%2 = 6,40 ; 15) = 15 -> 334,80 ; + 99,90
        self.assertEqual(order.total_cost(), Money.from_lira(434, 70))
        self.assertEqual(
            order.description(),
            "Fiziksel Ürün Siparişi + Hediye Paketi + Kargo Sigortası + Ekspres Teslimat",
        )

    def test_ayni_dekorator_iki_kez_eklenebilir(self):
        order = GiftWrapDecorator(GiftWrapDecorator(physical_order()))  # çift kat paket
        self.assertEqual(order.total_cost(), Money.from_lira(349, 70))

    def test_sarmalanan_siparis_kimligini_korur(self):
        base = physical_order()
        wrapped = InsuranceDecorator(GiftWrapDecorator(base))
        self.assertEqual(wrapped.order_id, base.order_id)
        self.assertEqual(wrapped.customer_name, base.customer_name)

    def test_asil_siparis_nesnesi_degismez(self):
        base = physical_order()
        GiftWrapDecorator(base)
        self.assertEqual(base.total_cost(), Money.from_lira(289, 90))

    def test_sira_sigorta_primini_degistirir(self):
        insured_gift = InsuranceDecorator(GiftWrapDecorator(physical_order(big_cart())))
        gift_after_insurance = GiftWrapDecorator(InsuranceDecorator(physical_order(big_cart())))
        # Önce paket sonra sigorta: paket de sigortalanır (2029,90'ın %2'si = 40,60)
        self.assertEqual(insured_gift.total_cost(), Money.from_lira(2070, 50))
        # Önce sigorta sonra paket: yalnızca sipariş sigortalanır (2000'in %2'si = 40)
        self.assertEqual(gift_after_insurance.total_cost(), Money.from_lira(2069, 90))


class TypeAndRuleTests(unittest.TestCase):
    def test_dekorator_da_bir_siparis_bilesenidir(self):
        self.assertIsInstance(GiftWrapDecorator(physical_order()), OrderComponent)

    def test_taban_dekorator_tek_basina_kullanilamaz(self):
        with self.assertRaises(TypeError):
            OrderDecorator(physical_order())

    def test_on_siparise_kargo_hizmeti_eklenebilir(self):
        pre_order = PreOrderFactory().place_order(small_cart())
        order = GiftWrapDecorator(pre_order)
        self.assertEqual(order.total_cost(), Money.from_lira(269, 90))  # 240 + 29,90

    def test_dijital_siparise_kargo_hizmeti_eklenemez(self):
        digital = DigitalOrderFactory().place_order(small_cart())
        for decorator in (GiftWrapDecorator, InsuranceDecorator, ExpressDeliveryDecorator):
            with self.subTest(decorator=decorator.__name__):
                with self.assertRaises(ValueError):
                    decorator(digital)


class OpenClosedTests(unittest.TestCase):
    """Yeni ek hizmet, mevcut hiçbir sınıf değiştirilmeden eklenebilir."""

    def test_yeni_hizmet_sadece_yeni_bir_sinifla_eklenir(self):
        class CouponDecorator(OrderDecorator):
            """Sabit tutarlı indirim kuponu (dijital siparişte de geçerli)."""

            def __init__(self, order: OrderComponent, discount: Money) -> None:
                super().__init__(order)
                self._discount = discount

            def description(self) -> str:
                return f"{self._order.description()} + Kupon"

            def total_cost(self) -> Money:
                return max(self._order.total_cost() - self._discount, Money.zero())

        digital = DigitalOrderFactory().place_order(small_cart())
        order = CouponDecorator(digital, Money.from_lira(40))
        self.assertEqual(order.total_cost(), Money.from_lira(200))


if __name__ == "__main__":
    unittest.main()
