from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_commands import Command
from ._node import _Node
from ._source import SourceSpan

@final
class Program(_Node):
    __match_args__ = ("complete_commands",)
    def __new__(cls, complete_commands: tuple[CompoundList, ...]) -> Self: ...
    @property
    def complete_commands(self) -> tuple[CompoundList, ...]: ...

@final
class CompoundList(_Node):
    __match_args__ = ("items",)
    def __new__(cls, items: tuple[CompoundListItem, ...]) -> Self: ...
    @property
    def items(self) -> tuple[CompoundListItem, ...]: ...

@final
class CompoundListItem(_Node):
    __match_args__ = ("list", "separator")
    def __new__(cls, list: AndOrList, separator: SeparatorOperator) -> Self: ...  # noqa: A002
    @property
    def list(self) -> AndOrList: ...
    @property
    def separator(self) -> SeparatorOperator: ...

@final
class SeparatorOperator(_Node):
    Async: ClassVar[SeparatorOperator]
    Sequence: ClassVar[SeparatorOperator]

@final
class AndOrList(_Node):
    __match_args__ = ("first", "additional")
    def __new__(cls, first: Pipeline, additional: tuple[AndOr, ...]) -> Self: ...
    @property
    def first(self) -> Pipeline: ...
    @property
    def additional(self) -> tuple[AndOr, ...]: ...

@disjoint_base
class AndOr(_Node):
    """An operator and the pipeline that follows it."""
    @final
    class And(AndOr):
        """`&&`."""

        __match_args__ = ("pipeline",)
        def __new__(cls, pipeline: Pipeline) -> Self: ...
        @property
        def pipeline(self) -> Pipeline: ...

    @final
    class Or(AndOr):
        """`||`."""

        __match_args__ = ("pipeline",)
        def __new__(cls, pipeline: Pipeline) -> Self: ...
        @property
        def pipeline(self) -> Pipeline: ...

@disjoint_base
class PipelineTimed(_Node):
    @final
    class Timed(PipelineTimed):
        """`time`."""

        __match_args__ = ("loc",)
        def __new__(cls, loc: SourceSpan) -> Self: ...
        @property
        def loc(self) -> SourceSpan: ...

    @final
    class TimedWithPosixOutput(PipelineTimed):
        """`time -p`."""

        __match_args__ = ("loc",)
        def __new__(cls, loc: SourceSpan) -> Self: ...
        @property
        def loc(self) -> SourceSpan: ...

@final
class Pipeline(_Node):
    """`bang` is true for a leading `!`, which negates the exit status."""

    __match_args__ = ("timed", "bang", "seq")
    def __new__(
        cls, timed: PipelineTimed | None, bang: bool, seq: tuple[Command, ...]
    ) -> Self: ...
    @property
    def timed(self) -> PipelineTimed | None: ...
    @property
    def bang(self) -> bool: ...
    @property
    def seq(self) -> tuple[Command, ...]: ...
