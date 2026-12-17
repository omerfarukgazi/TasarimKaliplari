"""Senaryo testleri: Singleton (tek sipariş deposu)."""

import threading
import unittest

from ecommerce.core import IdGenerator
from ecommerce.decorators import GiftWrapDecorator
from ecommerce.factories import DigitalOrderFactory, PhysicalOrderFactory
from ecommerce.repository import OrderNotFoundError, OrderRepository
from tests.helpers import physical_order, small_cart


class RepositoryTestCase(unittest.TestCase):
    def setUp(self) -> None:
        OrderRepository.instance().clear()
        self.addCleanup(OrderRepository.instance().clear)


class SingleInstanceTests(RepositoryTestCase):
    def test_her_cagri_ayni_nesneyi_dondurur(self):
        self.assertIs(OrderRepository(), OrderRepository())
        self.assertIs(OrderRepository.instance(), OrderRepository())

    def test_bir_yerde_kaydedilen_siparis_her_yerden_gorulur(self):
        order = physical_order()
        OrderRepository().save(order)  # örneğin sipariş ekranı kaydediyor
        found = OrderRepository.instance().get(order.order_id)  # ödeme tarafı okuyor
        self.assertIs(found, order)

    def test_ayni_anda_cagiran_is_parcaciklari_tek_nesne_alir(self):
        results: list[OrderRepository] = []
        start = threading.Barrier(8)

        def worker() -> None:
            start.wait()  # hepsi aynı anda başlasın
            results.append(OrderRepository.instance())

        threads = [threading.Thread(target=worker) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertEqual(len({id(repo) for repo in results}), 1)


class StorageTests(RepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.repo = OrderRepository.instance()

    def test_farkli_turde_siparisler_ayni_depoda_tutulur(self):
        ids = IdGenerator()
        self.repo.save(PhysicalOrderFactory(ids).place_order(small_cart()))
        self.repo.save(DigitalOrderFactory(ids).place_order(small_cart()))
        self.assertEqual(self.repo.count(), 2)

    def test_sarmalanmis_siparis_eski_kaydin_yerine_gecer(self):
        order = physical_order()
        self.repo.save(order)
        wrapped = GiftWrapDecorator(order)
        self.repo.save(wrapped)

        self.assertEqual(self.repo.count(), 1)
        self.assertIs(self.repo.get(order.order_id), wrapped)

    def test_olmayan_siparis_istenince_anlasilir_hata_verir(self):
        with self.assertRaises(OrderNotFoundError):
            self.repo.get("ORD-9999")

    def test_siparis_silinebilir(self):
        order = physical_order()
        self.repo.save(order)
        self.repo.remove(order.order_id)
        self.assertFalse(self.repo.contains(order.order_id))
        with self.assertRaises(OrderNotFoundError):
            self.repo.remove(order.order_id)


if __name__ == "__main__":
    unittest.main()
