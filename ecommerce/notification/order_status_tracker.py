from __future__ import annotations

from ecommerce.notification.order_observer import IOrderObserver, OrderStatusEvent
from ecommerce.notification.order_status import OrderStatus
from ecommerce.notification.order_subject import OrderSubject
from ecommerce.orders.order_component import OrderComponent


class InvalidStatusTransition(ValueError):
    """Sipariş akışına aykırı bir durum değişikliği istendi."""


class OrderStatusTracker(OrderSubject):
    """Bir siparişin durumunu tutar ve değişince gözlemcilere haber verir.

    [Observer] rolü: ConcreteSubject

    Siparişi OrderComponent olarak tanır; sade bir sipariş de, dekoratörlerle
    sarmalanmış bir sipariş de aynı şekilde takip edilir.

    Durum yalnızca ileri doğru ve birer adım ilerler:
        (yeni) -> Sipariş Alındı -> Kargoya Verildi -> Teslim Edildi
    """

    _FLOW = list(OrderStatus)

    def __init__(self, order: OrderComponent) -> None:
        self._order = order
        self._status: OrderStatus | None = None
        self._previous_status: OrderStatus | None = None
        self._observers: list[IOrderObserver] = []

    @property
    def order(self) -> OrderComponent:
        return self._order

    @property
    def status(self) -> OrderStatus | None:
        return self._status

    def attach(self, observer: IOrderObserver) -> None:
        if observer not in self._observers:  # Aynı gözlemci iki kez bildirim almasın
            self._observers.append(observer)

    def detach(self, observer: IOrderObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self) -> None:
        if self._status is None:
            return
        event = OrderStatusEvent(
            order_id=self._order.order_id,
            customer_name=self._order.customer_name,
            old_status=self._previous_status,
            new_status=self._status,
        )
        # Listenin kopyası üzerinde dönüyoruz: bir gözlemci bildirim sırasında
        # kendini listeden çıkarırsa döngü bozulmasın.
        for observer in list(self._observers):
            observer.update(event)

    def change_status(self, new_status: OrderStatus) -> None:
        expected = self._next_status()
        if new_status is not expected:
            current = self._status.value if self._status else "yeni sipariş"
            allowed = expected.value if expected else "yok (sipariş tamamlandı)"
            raise InvalidStatusTransition(
                f"'{current}' durumundan '{new_status.value}' durumuna geçilemez. "
                f"Beklenen sonraki durum: {allowed}."
            )
        self._previous_status = self._status
        self._status = new_status
        self.notify()

    def _next_status(self) -> OrderStatus | None:
        if self._status is None:
            return self._FLOW[0]
        index = self._FLOW.index(self._status)
        return self._FLOW[index + 1] if index + 1 < len(self._FLOW) else None
