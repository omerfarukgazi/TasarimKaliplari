"""[Factory Method] rolü: ConcreteCreator (üç adet).

Her biri fabrika metodunu ezerek kendi somut ürününü üretir. Yeni bir
sipariş türü eklemek için mevcut hiçbir sınıfa dokunulmaz: yeni bir ürün
sınıfı ve yeni bir fabrika yazılır (Open/Closed Principle).
"""

from __future__ import annotations

from ecommerce.factories.order_factory import OrderFactory
from ecommerce.orders.digital_order import DigitalOrder
from ecommerce.orders.order import Order, OrderRequest
from ecommerce.orders.physical_order import PhysicalOrder
from ecommerce.orders.subscription_order import SubscriptionOrder


class PhysicalOrderFactory(OrderFactory):
    """Üretir: PhysicalOrder"""

    def _create_order(self, order_id: str, request: OrderRequest) -> Order:
        return PhysicalOrder(order_id, request.customer_name, request.items)


class DigitalOrderFactory(OrderFactory):
    """Üretir: DigitalOrder"""

    def _create_order(self, order_id: str, request: OrderRequest) -> Order:
        return DigitalOrder(order_id, request.customer_name, request.items)


class SubscriptionOrderFactory(OrderFactory):
    """Üretir: SubscriptionOrder"""

    def _create_order(self, order_id: str, request: OrderRequest) -> Order:
        return SubscriptionOrder(
            order_id, request.customer_name, request.items, request.subscription_months
        )
