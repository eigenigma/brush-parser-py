from typing import ClassVar, Self, final

from ._ast_compound import DoGroupCommand
from ._ast_lists import CompoundList
from ._ast_words import UnexpandedArithmeticExpr, Word
from ._node import _Node
from ._source import SourceSpan

@final
class ForClauseCommand(_Node):
    """`for name [in words]; do ...; done`. `values` is `None` when `in` is absent."""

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
    """`for (( initializer; condition; updater )); do ...; done`."""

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
    """`case value in cases esac`."""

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
    """One `patterns) cmd ;;` branch of a case clause."""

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
    ExitCase: ClassVar[CaseItemPostAction]
    UnconditionallyExecuteNextCaseItem: ClassVar[CaseItemPostAction]
    ContinueEvaluatingCases: ClassVar[CaseItemPostAction]

@final
class IfClauseCommand(_Node):
    """`if condition; then ...; [elses] fi`."""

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
