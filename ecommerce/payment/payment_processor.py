from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ecommerce.core.money import Money


@dataclass(frozen=True)
class PaymentResult:
    """Bütün ödeme sağlayıcılarının sonucunun sistemdeki TEK ortak biçimi."""

    success: bool
    provider: str
    message: str
    transaction_id: str | None = None


class IPaymentProcessor(ABC):
    """Sistemin ödeme almak için bildiği tek arayüz.

    [Adapter] rolü: Target

    Sipariş tarafındaki kod yalnızca bu arayüzü tanır: tutar hep Money
    (TL), sonuç hep PaymentResult'tır. Sağlayıcıların kendi metot adları,
    para birimleri ve hata bildirme biçimleri adaptörlerin arkasında kalır.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def pay(self, order_id: str, amount: Money) -> PaymentResult: ...
