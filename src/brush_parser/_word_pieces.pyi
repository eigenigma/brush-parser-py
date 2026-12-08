from typing import Self, final

from typing_extensions import disjoint_base

from ._ast_words import UnexpandedArithmeticExpr
from ._node import _Node
from ._word_expressions import ParameterExpr

@final
class WordPieceWithSource(_Node):
    """A `WordPiece` and its span in the parsed string.

    `start` and `end` are char offsets into the string given to
    `parse_word` or `parse_heredoc` (for a `Word`, its `value`), nested
    pieces included; `end` is exclusive.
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
    """A piece of a word, as `parse_word` and `parse_heredoc` split it."""
    @final
    class Text(WordPiece):
        """Literal text, verbatim from the source.

        Inside double quotes or a heredoc it keeps quote and backslash
        characters; a `$` that starts no expansion is text too.
        """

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
        """`$'...'`, quotes excluded, escapes left undecoded."""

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
        """A tilde prefix such as `~` or `~user`."""

        __match_args__ = ("expr",)
        def __new__(cls, expr: TildeExpr) -> Self: ...
        @property
        def expr(self) -> TildeExpr: ...

    @final
    class ParameterExpansion(WordPiece):
        """`$x` or `${...}`."""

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
        """`` `...` ``, holding the command text unparsed.

        A backslash before a dollar sign, a backquote or another
        backslash is removed; then, if `command` ends in an odd number of
        backslashes, one more is appended. `command` is not a source slice.
        """

        __match_args__ = ("command",)
        def __new__(cls, command: str) -> Self: ...
        @property
        def command(self) -> str: ...

    @final
    class EscapeSequence(WordPiece):
        """A backslash and the character it escapes, backslash included."""

        __match_args__ = ("text",)
        def __new__(cls, text: str) -> Self: ...
        @property
        def text(self) -> str: ...

    @final
    class ArithmeticExpression(WordPiece):
        """`$((...))` or the legacy `$[...]`."""

        __match_args__ = ("expr",)
        def __new__(cls, expr: UnexpandedArithmeticExpr) -> Self: ...
        @property
        def expr(self) -> UnexpandedArithmeticExpr: ...

@disjoint_base
class TildeExpr(_Node):
    """The tilde prefix a `TildeExpansion` holds."""
    @final
    class Home(TildeExpr):
        """`~`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class UserHome(TildeExpr):
        """`~user`; also `~N` when N does not fit `n`."""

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
        """`~+N` or `~N`, `plus_used` true for `~+N`.

        `n` counts from 0 at the top of the directory stack.
        """

        __match_args__ = ("n", "plus_used")
        def __new__(cls, n: int, plus_used: bool) -> Self: ...
        @property
        def n(self) -> int: ...
        @property
        def plus_used(self) -> bool: ...

    @final
    class NthDirFromBottomOfDirStack(TildeExpr):
        """`~-N`, `n` counting from 0 at the bottom of the directory stack."""

        __match_args__ = ("n",)
        def __new__(cls, n: int) -> Self: ...
        @property
        def n(self) -> int: ...
