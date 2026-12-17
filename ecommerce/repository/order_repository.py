from __future__ import annotations

import threading

from ecommerce.orders.order_component import OrderComponent


class OrderNotFoundError(KeyError):
    """İstenen numarada kayıtlı sipariş yok."""


class OrderRepository:
    """Sistemdeki bütün siparişlerin tutulduğu tek kayıt yeri.

    [Singleton] rolü: Singleton

    Neden tek olmalı?
        Ödeme, bildirim ve sipariş işlemleri aynı siparişe farklı yerlerden
        ulaşır. Her biri kendi deposunu oluştursaydı bir yerde güncellenen
        sipariş başka bir yerde eski haliyle kalırdı. Bu sınıftan programda
        yalnızca bir nesne oluşur; herkes aynı depoyu görür.

    Nasıl sağlanıyor?
        * __new__ ezildi: OrderRepository() kaç kez çağrılırsa çağrılsın
          ilk oluşturulan nesne döner.
        * Oluşturma bir kilit (Lock) içinde yapılır: iki iş parçacığı aynı
          anda ilk çağrıyı yaparsa iki ayrı nesne oluşmaz.
        * instance() erişimi okunaklı kılan yardımcı metottur.

    Sarmalanmış bir sipariş (dekoratörlü hali) aynı numarayla tekrar
    kaydedilince eski kaydın yerine geçer; depoda her siparişin son hali durur.
    """

    _instance: OrderRepository | None = None
    _lock = threading.Lock()

    def __new__(cls) -> OrderRepository:
        if cls._instance is None:
            with cls._lock:
                # Kilidi bekleyen ikinci iş parçacığı nesneyi tekrar oluşturmasın.
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._orders = {}
                    cls._instance = instance
        return cls._instance

    @classmethod
    def instance(cls) -> OrderRepository:
        return cls()

    def save(self, order: OrderComponent) -> None:
        """Siparişi kaydeder; aynı numarada kayıt varsa son haliyle değiştirir."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> OrderComponent:
        try:
            return self._orders[order_id]
        except KeyError:
            raise OrderNotFoundError(f"{order_id} numaralı sipariş bulunamadı.") from None

    def remove(self, order_id: str) -> None:
        if self._orders.pop(order_id, None) is None:
            raise OrderNotFoundError(f"{order_id} numaralı sipariş bulunamadı.")

    def contains(self, order_id: str) -> bool:
        return order_id in self._orders

    def all(self) -> list[OrderComponent]:
        return list(self._orders.values())

    def count(self) -> int:
        return len(self._orders)

    def clear(self) -> None:
        """Bütün kayıtları siler (testlerde her senaryoyu temiz depoyla başlatmak için)."""
        self._orders.clear()
