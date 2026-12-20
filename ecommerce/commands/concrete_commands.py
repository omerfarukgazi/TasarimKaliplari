"""[Command] rolü: ConcreteCommand (üç adet).

Her komut execute() çalışmadan önceki durumu saklar; undo() o durumu geri
yükler. Dekoratörler mevcut siparişi değiştirmeyip yeni bir sarmal
oluşturduğu için geri almak, bir önceki sipariş nesnesine dönmek kadar basittir.
"""

from __future__ import annotations

from typing import Callable

from ecommerce.commands.order_command import OrderCommand
from ecommerce.commands.order_session import OrderSession
from ecommerce.core.money import Money
from ecommerce.decorators.coupon_decorator import CouponDecorator
from ecommerce.orders.order_component import OrderComponent
from ecommerce.repository.order_repository import OrderRepository


class _SessionCommand(OrderCommand):
    """Oturumdaki siparişi değiştiren komutların ortak geri alma mantığı."""

    def __init__(self, session: OrderSession) -> None:
        self._session = session
        self._previous: OrderComponent | None = None

    def execute(self) -> None:
        self._previous = self._session.order
        self._session.replace_order(self._build(self._previous))

    def undo(self) -> None:
        if self._previous is None:
            raise RuntimeError("Çalıştırılmamış bir komut geri alınamaz.")
        self._session.replace_order(self._previous)
        self._previous = None

    def _build(self, order: OrderComponent) -> OrderComponent:
        raise NotImplementedError


class AddServiceCommand(_SessionCommand):
    """Siparişe ek hizmet ekler (hediye paketi, sigorta, ekspres teslimat).

    Hangi hizmetin ekleneceği dışarıdan verilir; böylece her hizmet için ayrı
    komut sınıfı yazmak gerekmez.
    """

    def __init__(
        self,
        session: OrderSession,
        service_name: str,
        wrap: Callable[[OrderComponent], OrderComponent],
    ) -> None:
        super().__init__(session)
        self._service_name = service_name
        self._wrap = wrap

    @property
    def label(self) -> str:
        return f"Ek hizmet: {self._service_name}"

    def _build(self, order: OrderComponent) -> OrderComponent:
        return self._wrap(order)


class ApplyCouponCommand(_SessionCommand):
    """Siparişe indirim kuponu uygular."""

    def __init__(self, session: OrderSession, code: str, discount: Money) -> None:
        super().__init__(session)
        self._code = code
        self._discount = discount

    @property
    def label(self) -> str:
        return f"Kupon: {self._code} (-{self._discount})"

    def _build(self, order: OrderComponent) -> OrderComponent:
        return CouponDecorator(order, self._code, self._discount)


class SaveOrderCommand(OrderCommand):
    """Oturumdaki siparişin güncel halini tek sipariş deposuna (Singleton) kaydeder.

    Geri alınınca depo, komuttan önceki haline döner: önceden kayıt yoksa
    sipariş silinir, varsa eski hali geri yazılır.
    """

    def __init__(self, session: OrderSession) -> None:
        self._session = session
        self._repository = OrderRepository.instance()
        self._previous: OrderComponent | None = None
        self._saved_id: str | None = None

    @property
    def label(self) -> str:
        return "Siparişi kaydet"

    def execute(self) -> None:
        order = self._session.order
        self._saved_id = order.order_id
        self._previous = (
            self._repository.get(order.order_id)
            if self._repository.contains(order.order_id)
            else None
        )
        self._repository.save(order)

    def undo(self) -> None:
        if self._saved_id is None:
            raise RuntimeError("Çalıştırılmamış bir komut geri alınamaz.")
        if self._previous is None:
            self._repository.remove(self._saved_id)
        else:
            self._repository.save(self._previous)
        self._saved_id = None
