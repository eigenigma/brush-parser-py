from typing import ClassVar, type_check_only

@type_check_only
class _Node:
    __hash__: ClassVar[None]  # type: ignore[assignment]
    def __eq__(self, other: object, /) -> bool: ...
