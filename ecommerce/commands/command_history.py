from __future__ import annotations

from ecommerce.commands.order_command import OrderCommand


class CommandHistory:
    """Komutları çalıştırır, geçmişini tutar; geri alma ve yineleme sağlar.

    [Command] rolü: Invoker

    Invoker hangi komutun ne yaptığını bilmez; yalnızca execute() ve undo()
    çağırır. Bu yüzden yeni bir işlem türü eklemek için bu sınıf değişmez.

    Geri alınan bir komuttan sonra yeni bir komut çalıştırılırsa, yinelenebilir
    komutlar silinir (metin editörlerindeki Ctrl+Z / Ctrl+Y davranışı).
    """

    def __init__(self) -> None:
        self._done: list[OrderCommand] = []
        self._undone: list[OrderCommand] = []

    def run(self, command: OrderCommand) -> None:
        command.execute()
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> bool:
        """Son komutu geri alır. Geri alınacak komut yoksa False döner."""
        if not self._done:
            return False
        command = self._done.pop()
        command.undo()
        self._undone.append(command)
        return True

    def redo(self) -> bool:
        """Son geri alınan komutu tekrar çalıştırır. Yoksa False döner."""
        if not self._undone:
            return False
        command = self._undone.pop()
        command.execute()
        self._done.append(command)
        return True

    @property
    def labels(self) -> list[str]:
        """Şu an geçerli olan işlemlerin sırayla açıklamaları."""
        return [command.label for command in self._done]
