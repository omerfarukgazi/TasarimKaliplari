from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.orders.order_component import OrderComponent


class OrderDecorator(OrderComponent):
    """Ek hizmet dekoratörlerinin taban sınıfı.

    [Decorator] rolü: Decorator

    İki ilişki aynı anda kurulur:
      * OrderComponent'tan TÜRER     -> tip uyumu: sarmalanmış sipariş de
                                        bir sipariştir, tekrar sarmalanabilir.
      * içinde bir OrderComponent TUTAR -> davranışını kalıtımla değil,
                                        sarmaladığı nesneye devrederek kazanır.

    Buradaki metotlar çağrıyı olduğu gibi içteki nesneye iletir. Somut
    dekoratörler yalnızca değiştirmek istediklerini ezer.
    """

    def __init__(self, order: OrderComponent) -> None:
        if type(self) is OrderDecorator:
            raise TypeError("OrderDecorator tek başına kullanılamaz; somut bir dekoratör seçin.")
        self._order = order

    @property
    def order_id(self) -> str:
        return self._order.order_id

    @property
    def customer_name(self) -> str:
        return self._order.customer_name

    def description(self) -> str:
        return self._order.description()

    def total_cost(self) -> Money:
        return self._order.total_cost()

    def is_shippable(self) -> bool:
        return self._order.is_shippable()

    def _require_shippable(self, service_name: str) -> None:
        """Kargoya bağlı hizmetler, kargosu olmayan siparişe eklenemez."""
        if not self._order.is_shippable():
            raise ValueError(
                f"{service_name} yalnızca kargoyla gönderilen siparişlere eklenebilir "
                f"({self._order.description()})."
            )
