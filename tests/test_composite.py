"""Senaryo testleri: Composite (ürün paketleri)."""

import unittest

from ecommerce.catalog import Product, ProductBundle, ProductComponent
from ecommerce.core import Money


def keyboard() -> Product:
    return Product("Mekanik Klavye", Money.from_lira(1000))


def mouse() -> Product:
    return Product("Oyuncu Mouse", Money.from_lira(500))


class LeafTests(unittest.TestCase):
    def test_tek_urun_kendi_fiyatini_bilir(self):
        self.assertEqual(keyboard().price(), Money.from_lira(1000))
        self.assertEqual(keyboard().item_count(), 1)

    def test_gecersiz_urun_reddedilir(self):
        with self.assertRaises(ValueError):
            Product("Bedava", Money.zero())
        with self.assertRaises(ValueError):
            Product("  ", Money.from_lira(10))


class BundleTests(unittest.TestCase):
    def test_paket_fiyati_cocuklarin_toplamindan_indirim_dusulerek_bulunur(self):
        bundle = ProductBundle("Oyuncu Seti", discount_percent=10).add(keyboard()).add(mouse())
        self.assertEqual(bundle.list_price(), Money.from_lira(1500))
        self.assertEqual(bundle.price(), Money.from_lira(1350))
        self.assertEqual(bundle.item_count(), 2)

    def test_ic_ice_paketlerde_her_paket_kendi_indirimini_uygular(self):
        inner = ProductBundle("Oyuncu Seti", discount_percent=10).add(keyboard()).add(mouse())  # 1350
        headset = Product("Kulaklık", Money.from_lira(650))
        outer = ProductBundle("Yayıncı Paketi", discount_percent=20).add(inner).add(headset)
        # (1350 + 650) = 2000, %20 indirim -> 1600
        self.assertEqual(outer.price(), Money.from_lira(1600))
        self.assertEqual(outer.item_count(), 3)

    def test_istemci_urun_ve_paketi_ayni_sekilde_kullanir(self):
        components: list[ProductComponent] = [
            keyboard(),
            ProductBundle("Set", discount_percent=0).add(keyboard()).add(mouse()),
        ]
        total = Money.zero()
        for component in components:  # isinstance kontrolü yok
            total += component.price()
        self.assertEqual(total, Money.from_lira(2500))

    def test_bos_paket_satilamaz(self):
        with self.assertRaises(ValueError):
            ProductBundle("Boş").price()

    def test_paket_kendi_icine_eklenemez(self):
        outer = ProductBundle("Dış")
        inner = ProductBundle("İç")
        outer.add(inner)
        with self.assertRaises(ValueError):
            outer.add(outer)
        with self.assertRaises(ValueError):
            inner.add(outer)  # İç -> Dış -> İç döngüsü

    def test_gecersiz_indirim_reddedilir(self):
        with self.assertRaises(ValueError):
            ProductBundle("Set", discount_percent=100)

    def test_cocuk_cikarilinca_fiyat_guncellenir(self):
        m = mouse()
        bundle = ProductBundle("Set").add(keyboard()).add(m)
        bundle.remove(m)
        self.assertEqual(bundle.price(), Money.from_lira(1000))

    def test_agac_gorunumu_girintili_olusur(self):
        inner = ProductBundle("Oyuncu Seti", discount_percent=10).add(keyboard()).add(mouse())
        outer = ProductBundle("Yayıncı Paketi").add(inner)
        lines = outer.lines()
        self.assertTrue(lines[0].startswith("+ Yayıncı Paketi"))
        self.assertTrue(lines[1].startswith("  + Oyuncu Seti"))
        self.assertTrue(lines[2].startswith("    - Mekanik Klavye"))


if __name__ == "__main__":
    unittest.main()
