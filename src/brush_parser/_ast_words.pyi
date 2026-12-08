from typing import Self, final

from ._node import _Node
from ._source import SourceSpan

@final
class Word(_Node):
    """A word exactly as the tokenizer produced it, unexpanded."""

    __match_args__ = ("value", "loc")
    def __new__(cls, value: str, loc: SourceSpan | None) -> Self: ...
    @property
    def value(self) -> str: ...
    @property
    def loc(self) -> SourceSpan | None: ...

@final
class UnexpandedArithmeticExpr(_Node):
    """Raw text, neither expanded nor parsed as arithmetic."""

    __match_args__ = ("value",)
    def __new__(cls, value: str) -> Self: ...
    @property
    def value(self) -> str: ...
