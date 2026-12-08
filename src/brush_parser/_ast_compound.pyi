from typing import Self, final

from typing_extensions import disjoint_base

from ._ast_clauses import (
    ArithmeticForClauseCommand,
    CaseClauseCommand,
    ForClauseCommand,
    IfClauseCommand,
    WhileOrUntilClauseCommand,
)
from ._ast_commands import Command
from ._ast_extended_test import ExtendedTestExprCommand
from ._ast_lists import CompoundList
from ._ast_redirects import RedirectList
from ._ast_words import UnexpandedArithmeticExpr, Word
from ._node import _Node
from ._source import SourceSpan

@disjoint_base
class CompoundCommand(_Node):
    """A compound command; each variant holds its payload in `command`.

    Redirections after it belong to the enclosing `Command.Compound` or
    `FunctionBody`.
    """
    @final
    class Arithmetic(CompoundCommand):
        """An arithmetic command; see `ArithmeticCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: ArithmeticCommand) -> Self: ...
        @property
        def command(self) -> ArithmeticCommand: ...

    @final
    class ArithmeticForClause(CompoundCommand):
        """An arithmetic `for` loop; see `ArithmeticForClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: ArithmeticForClauseCommand) -> Self: ...
        @property
        def command(self) -> ArithmeticForClauseCommand: ...

    @final
    class BraceGroup(CompoundCommand):
        """A brace group; see `BraceGroupCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: BraceGroupCommand) -> Self: ...
        @property
        def command(self) -> BraceGroupCommand: ...

    @final
    class Subshell(CompoundCommand):
        """A subshell; see `SubshellCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: SubshellCommand) -> Self: ...
        @property
        def command(self) -> SubshellCommand: ...

    @final
    class ForClause(CompoundCommand):
        """A `for` loop over words; see `ForClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: ForClauseCommand) -> Self: ...
        @property
        def command(self) -> ForClauseCommand: ...

    @final
    class CaseClause(CompoundCommand):
        """A `case` statement; see `CaseClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: CaseClauseCommand) -> Self: ...
        @property
        def command(self) -> CaseClauseCommand: ...

    @final
    class IfClause(CompoundCommand):
        """An `if` statement; see `IfClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: IfClauseCommand) -> Self: ...
        @property
        def command(self) -> IfClauseCommand: ...

    @final
    class WhileClause(CompoundCommand):
        """A `while` loop; see `WhileOrUntilClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: WhileOrUntilClauseCommand) -> Self: ...
        @property
        def command(self) -> WhileOrUntilClauseCommand: ...

    @final
    class UntilClause(CompoundCommand):
        """An `until` loop; see `WhileOrUntilClauseCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: WhileOrUntilClauseCommand) -> Self: ...
        @property
        def command(self) -> WhileOrUntilClauseCommand: ...

    @final
    class Coprocess(CompoundCommand):
        """A coprocess; see `CoprocessCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: CoprocessCommand) -> Self: ...
        @property
        def command(self) -> CoprocessCommand: ...

    @final
    class ExtendedTest(CompoundCommand):
        """An extended test; see `ExtendedTestExprCommand`."""

        __match_args__ = ("command",)
        def __new__(cls, command: ExtendedTestExprCommand) -> Self: ...
        @property
        def command(self) -> ExtendedTestExprCommand: ...

@final
class ArithmeticCommand(_Node):
    """`(( expr ))`.

    `((a) )`, whose closing parentheses are apart, is a subshell inside a
    subshell instead.
    """

    __match_args__ = ("expr", "loc")
    def __new__(cls, expr: UnexpandedArithmeticExpr, loc: SourceSpan) -> Self: ...
    @property
    def expr(self) -> UnexpandedArithmeticExpr: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class SubshellCommand(_Node):
    """`( list )`.

    Also the body of a process substitution, where `loc` covers `(list)`.
    """

    __match_args__ = ("list", "loc")
    def __new__(cls, list: CompoundList, loc: SourceSpan) -> Self: ...  # noqa: A002
    @property
    def list(self) -> CompoundList: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class BraceGroupCommand(_Node):
    """`{ list; }`."""

    __match_args__ = ("list", "loc")
    def __new__(cls, list: CompoundList, loc: SourceSpan) -> Self: ...  # noqa: A002
    @property
    def list(self) -> CompoundList: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class DoGroupCommand(_Node):
    """`do list; done`, or `{ list; }` as the body of an arithmetic `for` loop.

    `loc` covers the delimiters.
    """

    __match_args__ = ("list", "loc")
    def __new__(cls, list: CompoundList, loc: SourceSpan) -> Self: ...  # noqa: A002
    @property
    def list(self) -> CompoundList: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class CoprocessCommand(_Node):
    """`coproc [name] command`.

    `name` is set only when a compound command follows it: `coproc n a`
    runs the simple command `n a`. Redirections after the body belong to
    `body`, and `loc` stops before them.
    """

    __match_args__ = ("name", "body", "loc")
    def __new__(cls, name: Word | None, body: Command, loc: SourceSpan) -> Self: ...
    @property
    def name(self) -> Word | None: ...
    @property
    def body(self) -> Command: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class FunctionDefinition(_Node):
    """`fname() body` or `function fname [()] body`.

    `fname.loc` covers the name only, never the `function` keyword.
    """

    __match_args__ = ("fname", "body")
    def __new__(cls, fname: Word, body: FunctionBody) -> Self: ...
    @property
    def fname(self) -> Word: ...
    @property
    def body(self) -> FunctionBody: ...

@final
class FunctionBody(_Node):
    """A function's compound command and the redirections that follow it.

    `redirects` is `None` when no redirection follows; `|&` after the
    function adds its `2>&1` here.
    """

    __match_args__ = ("command", "redirects")
    def __new__(
        cls, command: CompoundCommand, redirects: RedirectList | None
    ) -> Self: ...
    @property
    def command(self) -> CompoundCommand: ...
    @property
    def redirects(self) -> RedirectList | None: ...
