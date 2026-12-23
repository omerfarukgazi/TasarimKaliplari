"""Uçtan uca demo: Factory Method, Decorator, Adapter, Observer, Singleton ve Command.

Çalıştırmak için:  python main.py
"""

from __future__ import annotations

import sys
from decimal import Decimal

from ecommerce.commands import (
    AddServiceCommand,
    ApplyCouponCommand,
    CommandHistory,
    OrderSession,
    SaveOrderCommand,
)
from ecommerce.core import Money
from ecommerce.decorators import ExpressDeliveryDecorator, GiftWrapDecorator, InsuranceDecorator
from ecommerce.factories import (
    DigitalOrderFactory,
    OrderFactory,
    PhysicalOrderFactory,
    PreOrderFactory,
    SubscriptionOrderFactory,
)
from ecommerce.notification import (
    EmailNotifier,
    InvalidStatusTransition,
    OrderStatus,
    OrderStatusTracker,
    PushNotifier,
    SmsNotifier,
)
from ecommerce.orders import OrderComponent, OrderItem, OrderRequest, PreOrder
from ecommerce.payment import IPaymentProcessor, PayoneerAdapter, PayTRAdapter
from ecommerce.payment.adaptees.payoneer_api import PayoneerApi
from ecommerce.payment.adaptees.paytr_api import PayTRApi
from ecommerce.repository import OrderRepository


def show(order: OrderComponent) -> None:
    print(f"  {order.order_id} | {order.customer_name}")
    print(f"    {order.description()}")
    print(f"    Toplam: {order.total_cost()}")


def charge(processor: IPaymentProcessor, order: OrderComponent) -> None:
    result = processor.pay(order.order_id, order.total_cost())
    outcome = "BAŞARILI" if result.success else "BAŞARISIZ"
    reference = f" | işlem no: {result.transaction_id}" if result.transaction_id else ""
    print(f"  {result.provider:<9} {outcome:<10} {result.message}{reference}")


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

    print("\n--- 3) Adapter: iki uyumsuz ödeme servisi, tek arayüz ---")
    processors: list[IPaymentProcessor] = [
        PayTRAdapter(PayTRApi()),
        PayoneerAdapter(PayoneerApi(), try_per_usd=Decimal("42.50")),
    ]
    print(f"Tahsil edilecek tutar: {order.total_cost()}")
    for processor in processors:
        charge(processor, order)

    print("\nSağlayıcı limitini aşan 120.000,00 TL'lik bir deneme:")
    huge = PhysicalOrderFactory().place_order(
        OrderRequest("Kurumsal Müşteri", [OrderItem("Sunucu", Money.from_lira(120_000))])
    )
    for processor in processors:
        charge(processor, huge)

    print("\n--- 4) Observer: durum değişince bildirimler kendiliğinden gider ---")
    tracker = OrderStatusTracker(order)
    push = PushNotifier("ayse-iphone")
    tracker.attach(EmailNotifier("ayse@example.com"))
    tracker.attach(SmsNotifier("+90 555 000 00 00"))
    tracker.attach(push)

    print(">> Durum: Sipariş Alındı")
    tracker.change_status(OrderStatus.RECEIVED)

    print("\n>> Müşteri anlık bildirimleri kapattı (detach)")
    tracker.detach(push)

    print("\n>> Durum: Kargoya Verildi")
    tracker.change_status(OrderStatus.SHIPPED)

    print("\n>> Durum: Teslim Edildi")
    tracker.change_status(OrderStatus.DELIVERED)

    print("\n>> Teslim edilmiş siparişi geri almaya çalışalım")
    try:
        tracker.change_status(OrderStatus.SHIPPED)
    except InvalidStatusTransition as error:
        print(f"  Reddedildi -> {error}")

    print("\n--- 5) Command: geri alınabilir sipariş işlemleri ---")
    session = OrderSession(physical)
    history = CommandHistory()
    history.run(AddServiceCommand(session, "Hediye paketi", GiftWrapDecorator))
    history.run(AddServiceCommand(session, "Ekspres teslimat", ExpressDeliveryDecorator))
    history.run(ApplyCouponCommand(session, "YILBASI100", Money.from_lira(100)))
    print("İşlem geçmişi:", " -> ".join(history.labels))
    show(session.order)

    print("\n>> Müşteri ekspres teslimattan vazgeçti: son iki işlem geri alınıyor (undo)")
    history.undo()
    history.undo()
    history.run(ApplyCouponCommand(session, "YILBASI100", Money.from_lira(100)))
    print("İşlem geçmişi:", " -> ".join(history.labels))
    show(session.order)

    print("\n--- 6) Singleton: bütün siparişler tek depoda ---")
    history.run(SaveOrderCommand(session))
    OrderRepository.instance().save(digital)
    print(f"OrderRepository() is OrderRepository.instance() -> {OrderRepository() is OrderRepository.instance()}")
    print(f"Depodaki sipariş sayısı: {OrderRepository.instance().count()}")
    for stored in OrderRepository.instance().all():
        print(f"  {stored.order_id}: {stored.description()} | {stored.total_cost()}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
