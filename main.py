"""İlk aşama demosu: Factory Method ve Decorator.

Çalıştırmak için:  python main.py
"""

from __future__ import annotations

import sys

from ecommerce.core import Money
from ecommerce.decorators import ExpressDeliveryDecorator, GiftWrapDecorator, InsuranceDecorator
from ecommerce.factories import (
    DigitalOrderFactory,
    OrderFactory,
    PhysicalOrderFactory,
    PreOrderFactory,
    SubscriptionOrderFactory,
)
from ecommerce.orders import OrderComponent, OrderItem, OrderRequest, PreOrder


def show(order: OrderComponent) -> None:
    print(f"  {order.order_id} | {order.customer_name}")
    print(f"    {order.description()}")
    print(f"    Toplam: {order.total_cost()}")


def main() -> None:
    print("--- 1) Factory Method: aynı kod, dört farklı fabrika ---")
    requests: list[tuple[OrderFactory, OrderRequest]] = [
        (
            PhysicalOrderFactory(),
            OrderRequest(
                "Ayşe Yılmaz",
                [
                    OrderItem("Mekanik Klavye", Money.from_lira(1450)),
                    OrderItem("Mouse Pad", Money.from_lira(120), 2),
                ],
            ),
        ),
        (
            DigitalOrderFactory(),
            OrderRequest("Mehmet Kaya", [OrderItem("Antivirüs Lisansı", Money.from_lira(349, 90), 2)]),
        ),
        (
            SubscriptionOrderFactory(),
            OrderRequest(
                "Zeynep Demir",
                [OrderItem("Bulut Depolama 100 GB", Money.from_lira(59, 90))],
                subscription_months=12,
            ),
        ),
        (
            PreOrderFactory(),
            OrderRequest("Can Öztürk", [OrderItem("Oyun Konsolu (çıkış: Mart)", Money.from_lira(24_999))]),
        ),
    ]
    orders = [factory.place_order(request) for factory, request in requests]
    for order in orders:
        show(order)

    physical, digital, _, pre_order = orders

    if isinstance(pre_order, PreOrder):
        print(f"    Kapora (şimdi): {pre_order.deposit()}")
        print(f"    Kalan (kargoda): {pre_order.remaining_balance()}")

    print("\n--- 2) Decorator: siparişe ek hizmet ekleme ---")
    order: OrderComponent = GiftWrapDecorator(physical, note="Yeni işin hayırlı olsun")
    order = InsuranceDecorator(order)
    order = ExpressDeliveryDecorator(order)
    show(order)

    print("\nDijital siparişe kargo hizmeti eklenemez:")
    try:
        ExpressDeliveryDecorator(digital)
    except ValueError as error:
        print(f"  Reddedildi -> {error}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
