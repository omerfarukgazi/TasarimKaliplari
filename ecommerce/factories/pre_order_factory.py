from __future__ import annotations

from ecommerce.factories.order_factory import OrderFactory
from ecommerce.orders.order import Order, OrderRequest
from ecommerce.orders.pre_order import PreOrder


class PreOrderFactory(OrderFactory):
    """Üretir: PreOrder

    [Factory Method] rolü: ConcreteCreator

    Bu sınıf, projeye sonradan eklenen sipariş türünün fabrikasıdır.
    Mevcut fabrikalara dokunmadan ayrı bir dosyada yazıldı.
    """

    def _create_order(self, order_id: str, request: OrderRequest) -> Order:
        return PreOrder(order_id, request.customer_name, request.items)
