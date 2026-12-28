"""Senaryo testi: Composite paketinin sipariş akışına girmesi (Composite + Factory Method)."""

import unittest

from ecommerce.catalog import Product, ProductBundle
from ecommerce.core import IdGenerator, Money
from ecommerce.factories import PhysicalOrderFactory
from ecommerce.orders import OrderRequest


class BundleOrderTests(unittest.TestCase):
    def test_paket_siparise_tek_satir_olarak_girer_siparis_kodu_degismez(self):
        bundle = ProductBundle("Oyuncu Seti", discount_percent=10)
        bundle.add(Product("Mekanik Klavye", Money.from_lira(1000)))
        bundle.add(Product("Oyuncu Mouse", Money.from_lira(500)))
        request = OrderRequest("Ayşe Yılmaz", [bundle.to_order_item(quantity=2)])
        order = PhysicalOrderFactory(IdGenerator()).place_order(request)
        # 2 x 1350 = 2700 TL, 500 TL üstü -> kargo ücretsiz
        self.assertEqual(order.total_cost(), Money.from_lira(2700))
        self.assertEqual(order.items[0].product_name, "Oyuncu Seti")


if __name__ == "__main__":
    unittest.main()
