from typing import Self, final

from typing_extensions import disjoint_base

from ._node import _Node

@disjoint_base
class BraceExpressionOrText(_Node):
    """A brace expression or the text around one."""
    @final
    class Expr(BraceExpressionOrText):
        """`{...}` with its members.

        Two or more comma-separated `Child` members, or exactly one
        sequence member.
        """

        __match_args__ = ("members",)
        def __new__(cls, members: tuple[BraceExpressionMember, ...]) -> Self: ...
        @property
        def members(self) -> tuple[BraceExpressionMember, ...]: ...

    @final
    class Text(BraceExpressionOrText):
        """Literal text, verbatim from the source.

        Quotes and backslashes are kept. Some malformed brace expressions,
        such as `{a}` or `{a,b`, are text.
        """

        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

@disjoint_base
class BraceExpressionMember(_Node):
    """A member of a `BraceExpressionOrText.Expr`."""
    @final
    class NumberSequence(BraceExpressionMember):
        """`{start..end}` or `{start..end..increment}` over integers.

        `end` is inclusive. `increment` is as written (1 when absent; 0 and
        negative values kept). `zero_padded_width` is set when either bound
        is written with a leading zero, optionally after `-` but not `+`;
        it is the length of the longer bound as written, sign included.
        """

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
        """`{start..end}` or `{start..end..increment}` over single characters.

        `end` is inclusive; `increment` is as in `NumberSequence`.
        """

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
        """One comma-separated member, itself text and nested expressions.

        An empty member is a single empty `Text`.
        """

        __match_args__ = ("items",)
        def __new__(cls, items: tuple[BraceExpressionOrText, ...]) -> Self: ...
        @property
        def items(self) -> tuple[BraceExpressionOrText, ...]: ...
