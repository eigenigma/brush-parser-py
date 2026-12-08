from typing import Self, final

from typing_extensions import disjoint_base

from ._ast_words import UnexpandedArithmeticExpr
from ._node import _Node
from ._word_expressions import ParameterExpr

@final
class WordPieceWithSource(_Node):
    """Char offsets into the whole string handed to the word parser.

    `start` and `end` are for nested pieces too; `end` exclusive.
    """

    __match_args__ = ("piece", "start", "end")
    def __new__(cls, piece: WordPiece, start: int, end: int) -> Self: ...
    @property
    def piece(self) -> WordPiece: ...
    @property
    def start(self) -> int: ...
    @property
    def end(self) -> int: ...

@disjoint_base
class WordPiece(_Node):
    @final
    class Text(WordPiece):
        """Unquoted and unescaped."""

        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

    @final
    class SingleQuotedText(WordPiece):
        """`'...'`, quotes excluded."""

        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

    @final
    class AnsiCQuotedText(WordPiece):
        """`$'...'`, quotes excluded."""

        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

    @final
    class DoubleQuotedSequence(WordPiece):
        """`"..."`, quotes excluded."""

        __match_args__ = ("pieces",)
        def __new__(cls, pieces: tuple[WordPieceWithSource, ...]) -> Self: ...
        @property
        def pieces(self) -> tuple[WordPieceWithSource, ...]: ...

    @final
    class GettextDoubleQuotedSequence(WordPiece):
        """`$"..."`, quotes excluded."""

        __match_args__ = ("pieces",)
        def __new__(cls, pieces: tuple[WordPieceWithSource, ...]) -> Self: ...
        @property
        def pieces(self) -> tuple[WordPieceWithSource, ...]: ...

    @final
    class TildeExpansion(WordPiece):
        __match_args__ = ("expr",)
        def __new__(cls, expr: TildeExpr) -> Self: ...
        @property
        def expr(self) -> TildeExpr: ...

    @final
    class ParameterExpansion(WordPiece):
        __match_args__ = ("expr",)
        def __new__(cls, expr: ParameterExpr) -> Self: ...
        @property
        def expr(self) -> ParameterExpr: ...

    @final
    class CommandSubstitution(WordPiece):
        """`$(...)`, holding the command text unparsed."""

        __match_args__ = ("command",)
        def __new__(cls, command: str) -> Self: ...
        @property
        def command(self) -> str: ...

    @final
    class BackquotedCommandSubstitution(WordPiece):
        """`` `...` ``, holding the command text unparsed."""

        __match_args__ = ("command",)
        def __new__(cls, command: str) -> Self: ...
        @property
        def command(self) -> str: ...

    @final
    class EscapeSequence(WordPiece):
        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

    @final
    class ArithmeticExpression(WordPiece):
        """`$((...))`."""

        __match_args__ = ("expr",)
        def __new__(cls, expr: UnexpandedArithmeticExpr) -> Self: ...
        @property
        def expr(self) -> UnexpandedArithmeticExpr: ...

@disjoint_base
class TildeExpr(_Node):
    @final
    class Home(TildeExpr):
        """`~`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class UserHome(TildeExpr):
        """`~user`."""

        __match_args__ = ("user",)
        def __new__(cls, user: str) -> Self: ...
        @property
        def user(self) -> str: ...

    @final
    class WorkingDir(TildeExpr):
        """`~+`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class OldWorkingDir(TildeExpr):
        """`~-`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class NthDirFromTopOfDirStack(TildeExpr):
        """`~+N` or `~N`."""

        __match_args__ = ("n", "plus_used")
        def __new__(cls, n: int, plus_used: bool) -> Self: ...
        @property
        def n(self) -> int: ...
        @property
        def plus_used(self) -> bool: ...

    @final
    class NthDirFromBottomOfDirStack(TildeExpr):
        """`~-N`."""

        __match_args__ = ("n",)
        def __new__(cls, n: int) -> Self: ...
        @property
        def n(self) -> int: ...
