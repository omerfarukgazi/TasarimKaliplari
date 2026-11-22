from __future__ import annotations

from abc import ABC, abstractmethod

from ecommerce.core.money import Money


class OrderComponent(ABC):
    """Bir siparişin dışarıya sunduğu ortak arayüz.

    [Decorator] rolü: Component
        Hem gerçek siparişler hem de onları sarmalayan dekoratörler bu
        arayüzü uygular. İstemci, elindeki nesnenin sade bir sipariş mi
        yoksa üç kat sarmalanmış bir sipariş mi olduğunu bilmez.

    Arayüz bilinçli olarak küçük tutuldu (Interface Segregation):
    sipariş durumu ve bildirim abonelikleri burada yoktur, onlar
    notification paketindeki OrderStatusTracker'ın işidir. Burada olsalardı
    her dekoratör kendi işiyle ilgisiz attach/detach metotlarını da
    iletmek zorunda kalırdı.
    """

    @property
    @abstractmethod
    def order_id(self) -> str: ...

    @property
    @abstractmethod
    def customer_name(self) -> str: ...

    @abstractmethod
    def description(self) -> str:
        """Siparişin okunabilir açıklaması (ek hizmetler dahil)."""

    @abstractmethod
    def total_cost(self) -> Money:
        """Müşterinin ödeyeceği toplam tutar (ek hizmetler dahil)."""

    @abstractmethod
    def is_shippable(self) -> bool:
        """Sipariş kargoyla mı gönderiliyor? Kargoya bağlı ek hizmetler buna bakar."""
