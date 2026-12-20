from __future__ import annotations

from ecommerce.orders.order_component import OrderComponent


class OrderSession:
    """Müşterinin üzerinde çalıştığı siparişi tutar (alışveriş oturumu).

    [Command] rolü: Receiver

    Komutlar asıl değişikliği bu nesne üzerinde yapar. Oturum, hangi
    komutun çalıştığını bilmez; yalnızca güncel siparişi tutar ve değiştirir.
    """

    def __init__(self, order: OrderComponent) -> None:
        self._order = order

    @property
    def order(self) -> OrderComponent:
        return self._order

    def replace_order(self, order: OrderComponent) -> None:
        if order.order_id != self._order.order_id:
            raise ValueError("Oturumdaki sipariş başka bir siparişle değiştirilemez.")
        self._order = order
