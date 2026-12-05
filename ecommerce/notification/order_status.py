from __future__ import annotations

from enum import Enum


class OrderStatus(Enum):
    """Bir siparişin geçtiği durumlar. Tanım sırası aynı zamanda akış sırasıdır."""

    RECEIVED = "Sipariş Alındı"
    SHIPPED = "Kargoya Verildi"
    DELIVERED = "Teslim Edildi"
