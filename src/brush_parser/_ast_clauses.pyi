from typing import ClassVar, Self, final

from ._ast_compound import DoGroupCommand
from ._ast_lists import CompoundList
from ._ast_words import UnexpandedArithmeticExpr, Word
from ._node import _Node
from ._source import SourceSpan

@final
class ForClauseCommand(_Node):
    """`for name [in words]; do ...; done`.

    `values` is `None` when `in` is absent or names no words; upstream does
    not tell the two apart.
    """

    __match_args__ = ("variable_name", "values", "body", "loc")
    def __new__(
        cls,
        variable_name: str,
        values: tuple[Word, ...] | None,
        body: DoGroupCommand,
        loc: SourceSpan,
    ) -> Self: ...
    @property
    def variable_name(self) -> str: ...
    @property
    def values(self) -> tuple[Word, ...] | None: ...
    @property
    def body(self) -> DoGroupCommand: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class ArithmeticForClauseCommand(_Node):
    """`for (( initializer; condition; updater )); do ...; done`.

    The body may also be a brace group. A part left empty parses as an
    `UnexpandedArithmeticExpr`, never `None`; its value is `""` unless the
    part holds a newline, which it keeps.
    """

    __match_args__ = ("initializer", "condition", "updater", "body", "loc")
    def __new__(
        cls,
        initializer: UnexpandedArithmeticExpr | None,
        condition: UnexpandedArithmeticExpr | None,
        updater: UnexpandedArithmeticExpr | None,
        body: DoGroupCommand,
        loc: SourceSpan,
    ) -> Self: ...
    @property
    def initializer(self) -> UnexpandedArithmeticExpr | None: ...
    @property
    def condition(self) -> UnexpandedArithmeticExpr | None: ...
    @property
    def updater(self) -> UnexpandedArithmeticExpr | None: ...
    @property
    def body(self) -> DoGroupCommand: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class CaseClauseCommand(_Node):
    """`case value in cases esac`; `cases` is empty for `case value in esac`."""

    __match_args__ = ("value", "cases", "loc")
    def __new__(
        cls, value: Word, cases: tuple[CaseItem, ...], loc: SourceSpan
    ) -> Self: ...
    @property
    def value(self) -> Word: ...
    @property
    def cases(self) -> tuple[CaseItem, ...]: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class CaseItem(_Node):
    """One `[(]patterns) [cmd] post_action` branch of a case clause.

    The last item may omit its terminator and then gets `ExitCase`. `loc`
    starts at the optional `(` and ends after the terminator. Without one,
    it ends after `)` when `cmd` is `None`, and otherwise where the span of
    `cmd` ends, which leaves out trailing redirections; it is `None` when
    `cmd` has no span, as for the redirection-only command `>f`.
    """

    __match_args__ = ("patterns", "cmd", "post_action", "loc")
    def __new__(
        cls,
        patterns: tuple[Word, ...],
        cmd: CompoundList | None,
        post_action: CaseItemPostAction,
        loc: SourceSpan | None,
    ) -> Self: ...
    @property
    def patterns(self) -> tuple[Word, ...]: ...
    @property
    def cmd(self) -> CompoundList | None: ...
    @property
    def post_action(self) -> CaseItemPostAction: ...
    @property
    def loc(self) -> SourceSpan | None: ...

@final
class CaseItemPostAction(_Node):
    """The terminator of a case item.

    `ExitCase` is `;;`, `UnconditionallyExecuteNextCaseItem` is `;&`, and
    `ContinueEvaluatingCases` is `;;&`; `sh_mode=True` rejects the last two.
    """

    ExitCase: ClassVar[CaseItemPostAction]
    UnconditionallyExecuteNextCaseItem: ClassVar[CaseItemPostAction]
    ContinueEvaluatingCases: ClassVar[CaseItemPostAction]

@final
class IfClauseCommand(_Node):
    """`if condition; then list; [elses] fi`.

    The field `then` holds `list`. `elses` is `None` when there is no
    `elif` or `else`.
    """

    __match_args__ = ("condition", "then", "elses", "loc")
    def __new__(
        cls,
        condition: CompoundList,
        then: CompoundList,
        elses: tuple[ElseClause, ...] | None,
        loc: SourceSpan,
    ) -> Self: ...
    @property
    def condition(self) -> CompoundList: ...
    @property
    def then(self) -> CompoundList: ...
    @property
    def elses(self) -> tuple[ElseClause, ...] | None: ...
    @property
    def loc(self) -> SourceSpan: ...

@final
class ElseClause(_Node):
    """`elif condition; then body`, or `else body` when `condition` is `None`."""

    __match_args__ = ("condition", "body")
    def __new__(cls, condition: CompoundList | None, body: CompoundList) -> Self: ...
    @property
    def condition(self) -> CompoundList | None: ...
    @property
    def body(self) -> CompoundList: ...

@final
class WhileOrUntilClauseCommand(_Node):
    """`while condition; do ...; done` or `until condition; do ...; done`.

    The enclosing `CompoundCommand.WhileClause` or
    `CompoundCommand.UntilClause` tells the two apart.
    """

    __match_args__ = ("condition", "body", "loc")
    def __new__(
        cls, condition: CompoundList, body: DoGroupCommand, loc: SourceSpan
    ) -> Self: ...
    @property
    def condition(self) -> CompoundList: ...
    @property
    def body(self) -> DoGroupCommand: ...
    @property
    def loc(self) -> SourceSpan: ...
