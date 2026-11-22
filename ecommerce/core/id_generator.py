from __future__ import annotations

import itertools


class IdGenerator:
    """Sıralı sipariş numarası üretir: ORD-0001, ORD-0002, ...

    Bir GoF kalıbı değildir. Fabrikalara dışarıdan verilebildiği için
    testlerde numaralar öngörülebilir olur.
    """

    def __init__(self, prefix: str = "ORD") -> None:
        self._prefix = prefix
        self._counter = itertools.count(1)

    def next_id(self) -> str:
        return f"{self._prefix}-{next(self._counter):04d}"
