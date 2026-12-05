from __future__ import annotations

from abc import ABC, abstractmethod

from ecommerce.notification.order_observer import IOrderObserver


class OrderSubject(ABC):
    """Gözlemlenebilen nesnenin arayüzü.

    [Observer] rolü: Subject

    Subject, gözlemcilerini yalnızca IOrderObserver olarak tanır; e-posta mı
    SMS mi olduklarını bilmez. İki taraf arasındaki gevşek bağ budur.
    """

    @abstractmethod
    def attach(self, observer: IOrderObserver) -> None: ...

    @abstractmethod
    def detach(self, observer: IOrderObserver) -> None: ...

    @abstractmethod
    def notify(self) -> None: ...
