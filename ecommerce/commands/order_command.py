from __future__ import annotations

from abc import ABC, abstractmethod


class OrderCommand(ABC):
    """Sipariş üzerinde yapılan bir işlemi nesne olarak temsil eder.

    [Command] rolü: Command

    İşlem bir nesne olunca saklanabilir, sıraya konabilir ve en önemlisi
    geri alınabilir. Her komut kendi "geri al" adımını da bilir.
    """

    @property
    @abstractmethod
    def label(self) -> str:
        """İşlem geçmişinde görünecek kısa açıklama."""

    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...
