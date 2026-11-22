from __future__ import annotations

from abc import ABC, abstractmethod

from ecommerce.core.id_generator import IdGenerator
from ecommerce.orders.order import Order, OrderRequest


class OrderFactory(ABC):
    """Sipariş fabrikalarının soyut taban sınıfı.

    [Factory Method] rolü: Creator

    GoF yapısındaki iki parça burada birebir vardır:
      * place_order()   -> GoF'taki "AnOperation": ürünü kullanan ORTAK akış
                           (doğrula -> numara ver -> üret). Her tür için aynıdır.
      * _create_order() -> GoF'taki "FactoryMethod": HANGİ somut siparişin
                           üretileceğine alt sınıf karar verir.

    Burada if/elif ile tür seçen tek bir fonksiyon YOKTUR; o yaklaşım
    "Simple Factory" olurdu ve her yeni türde bu sınıfın değişmesi gerekirdi.
    """

    def __init__(self, id_generator: IdGenerator | None = None) -> None:
        self._id_generator = id_generator or _default_id_generator

    def place_order(self, request: OrderRequest) -> Order:
        self._validate(request)
        order_id = self._id_generator.next_id()
        return self._create_order(order_id, request)

    @abstractmethod
    def _create_order(self, order_id: str, request: OrderRequest) -> Order:
        """Fabrika metodu. Alt çizgi: istemci doğrulamayı atlayıp bunu doğrudan çağırmamalı."""

    @staticmethod
    def _validate(request: OrderRequest) -> None:
        if not request.customer_name.strip():
            raise ValueError("Müşteri adı boş olamaz.")
        if not request.items:
            raise ValueError("Sipariş en az bir ürün içermelidir.")
        for item in request.items:
            if item.quantity <= 0:
                raise ValueError(f"Ürün adedi pozitif olmalıdır: {item.product_name}")
            if item.unit_price.kurus <= 0:
                raise ValueError(f"Ürün fiyatı pozitif olmalıdır: {item.product_name}")


# Kendi sayacını vermeyen bütün fabrikalar bunu paylaşır; böylece farklı
# fabrikalardan çıkan siparişlerin numaraları çakışmaz.
_default_id_generator = IdGenerator()
