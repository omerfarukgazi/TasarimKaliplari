"""[Observer] rolü: ConcreteObserver (üç adet).

Gerçek e-posta/SMS gönderilmez; simülasyon olarak mesaj ekrana yazılır ve
`sent` listesinde saklanır (testler bu listeye bakar).

Yeni bir bildirim kanalı (ör. WhatsApp) eklemek için IOrderObserver'dan
türeyen yeni bir sınıf yazmak yeterlidir; OrderStatusTracker değişmez.
"""

from __future__ import annotations

from ecommerce.notification.order_observer import IOrderObserver, OrderStatusEvent
from ecommerce.notification.order_status import OrderStatus


class EmailNotifier(IOrderObserver):
    """Her durum değişikliğinde müşteriye e-posta gönderir."""

    def __init__(self, email_address: str) -> None:
        self._email_address = email_address
        self.sent: list[str] = []

    def update(self, event: OrderStatusEvent) -> None:
        message = (
            f"[E-POSTA -> {self._email_address}] Sayın {event.customer_name}, "
            f"{event.order_id} numaralı siparişinizin durumu: {event.new_status.value}."
        )
        self.sent.append(message)
        print(message)


class SmsNotifier(IOrderObserver):
    """Yalnızca kargo ve teslimat aşamalarında kısa mesaj gönderir.

    Her gözlemci olaya kendi bildiği gibi tepki verir: SMS ücretli olduğu
    için "Sipariş Alındı" aşamasında gönderilmez.
    """

    _NOTIFIED_STATUSES = (OrderStatus.SHIPPED, OrderStatus.DELIVERED)

    def __init__(self, phone_number: str) -> None:
        self._phone_number = phone_number
        self.sent: list[str] = []

    def update(self, event: OrderStatusEvent) -> None:
        if event.new_status not in self._NOTIFIED_STATUSES:
            return
        message = f"[SMS -> {self._phone_number}] {event.order_id}: {event.new_status.value}"
        self.sent.append(message)
        print(message)


class PushNotifier(IOrderObserver):
    """Her durum değişikliğinde mobil uygulamaya anlık bildirim gönderir."""

    def __init__(self, device_token: str) -> None:
        self._device_token = device_token
        self.sent: list[str] = []

    def update(self, event: OrderStatusEvent) -> None:
        message = (
            f"[PUSH -> {self._device_token}] Siparişiniz güncellendi: "
            f"{event.new_status.value} ({event.order_id})"
        )
        self.sent.append(message)
        print(message)
