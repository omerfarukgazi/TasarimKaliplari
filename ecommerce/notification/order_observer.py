from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ecommerce.notification.order_status import OrderStatus


@dataclass(frozen=True)
class OrderStatusEvent:
    """Durum değişikliğinin gözlemcilere taşınan özeti.

    "Push" modeli kullanıyoruz: gözlemcinin ihtiyaç duyacağı bilgi olayın
    içinde gelir, gözlemci dönüp Subject'i sorgulamak zorunda kalmaz.
    """

    order_id: str
    customer_name: str
    old_status: OrderStatus | None
    new_status: OrderStatus


class IOrderObserver(ABC):
    """Sipariş durumu değişince haberdar edilmek isteyenlerin arayüzü.

    [Observer] rolü: Observer
    """

    @abstractmethod
    def update(self, event: OrderStatusEvent) -> None: ...
