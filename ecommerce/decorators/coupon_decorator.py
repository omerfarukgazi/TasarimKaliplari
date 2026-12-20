from __future__ import annotations

from ecommerce.core.money import Money
from ecommerce.decorators.order_decorator import OrderDecorator
from ecommerce.orders.order_component import OrderComponent


class CouponDecorator(OrderDecorator):
    """Siparişe sabit tutarlı indirim kuponu uygular.

    [Decorator] rolü: ConcreteDecorator

    İş kuralı: Toplam tutardan kupon tutarı düşülür, sonuç sıfırın altına
    inmez. Kargoya bağlı olmadığı için her sipariş türüne uygulanabilir.
    """

    def __init__(self, order: OrderComponent, code: str, discount: Money) -> None:
        super().__init__(order)
        if discount.kurus <= 0:
            raise ValueError("Kupon tutarı pozitif olmalıdır.")
        self._code = code
        self._discount = discount

    def description(self) -> str:
        return f"{self._order.description()} + Kupon ({self._code})"

    def total_cost(self) -> Money:
        return max(self._order.total_cost() - self._discount, Money.zero())
