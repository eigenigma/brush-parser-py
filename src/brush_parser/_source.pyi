from typing import Self, final

from ._node import _Node

@final
class SourcePosition(_Node):
    """A position in the `str` handed to `parse_program`.

    `index` is the 0-based char index, converted from the byte offset
    upstream reports. `line` and `column` are 1-based; `column` counts
    chars within the line.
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
    """A range of the `str` handed to `parse_program`; `end` is exclusive.

    While a here document is pending, upstream starts a word's span one
    char early: in `cat <<EOF b`, the span of `b` also covers the blank
    before it.
    """

    __match_args__ = ("start", "end")
    def __new__(cls, start: SourcePosition, end: SourcePosition) -> Self: ...
    @property
    def start(self) -> SourcePosition: ...
    @property
    def end(self) -> SourcePosition: ...
