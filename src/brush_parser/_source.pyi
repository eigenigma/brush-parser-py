from typing import Self, final

from ._node import _Node

@final
class SourcePosition(_Node):
    """`index` is a 0-based char index, converted from the byte offset upstream reports.

    `line` and `column` are 1-based.
    """

    __match_args__ = ("index", "line", "column")
    def __new__(cls, index: int, line: int, column: int) -> Self: ...
    @property
    def index(self) -> int: ...
    @property
    def line(self) -> int: ...
    @property
    def column(self) -> int: ...

@final
class SourceSpan(_Node):
    """`end` is exclusive."""

    __match_args__ = ("start", "end")
    def __new__(cls, start: SourcePosition, end: SourcePosition) -> Self: ...
    @property
    def start(self) -> SourcePosition: ...
    @property
    def end(self) -> SourcePosition: ...
