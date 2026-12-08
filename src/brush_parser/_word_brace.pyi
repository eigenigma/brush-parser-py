from typing import Self, final

from typing_extensions import disjoint_base

from ._node import _Node

@disjoint_base
class BraceExpressionOrText(_Node):
    @final
    class Expr(BraceExpressionOrText):
        """`{...}`, holding the comma-separated members."""

        __match_args__ = ("members",)
        def __new__(cls, members: tuple[BraceExpressionMember, ...]) -> Self: ...
        @property
        def members(self) -> tuple[BraceExpressionMember, ...]: ...

    @final
    class Text(BraceExpressionOrText):
        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

@disjoint_base
class BraceExpressionMember(_Node):
    @final
    class NumberSequence(BraceExpressionMember):
        """`{start..end..increment}` over integers, `end` inclusive."""

        __match_args__ = ("start", "end", "increment", "zero_padded_width")
        def __new__(
            cls, start: int, end: int, increment: int, zero_padded_width: int | None
        ) -> Self: ...
        @property
        def start(self) -> int: ...
        @property
        def end(self) -> int: ...
        @property
        def increment(self) -> int: ...
        @property
        def zero_padded_width(self) -> int | None: ...

    @final
    class CharSequence(BraceExpressionMember):
        """`{start..end..increment}` over single characters, `end` inclusive."""

        __match_args__ = ("start", "end", "increment")
        def __new__(cls, start: str, end: str, increment: int) -> Self: ...
        @property
        def start(self) -> str: ...
        @property
        def end(self) -> str: ...
        @property
        def increment(self) -> int: ...

    @final
    class Child(BraceExpressionMember):
        """One comma-separated member, itself text and nested expressions."""

        __match_args__ = ("items",)
        def __new__(cls, items: tuple[BraceExpressionOrText, ...]) -> Self: ...
        @property
        def items(self) -> tuple[BraceExpressionOrText, ...]: ...
