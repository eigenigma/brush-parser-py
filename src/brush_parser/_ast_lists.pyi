from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_commands import Command
from ._node import _Node
from ._source import SourceSpan

@final
class Program(_Node):
    """A parsed program: one `CompoundList` per complete command.

    A complete command ends at a newline outside any construct; a trailing
    operator such as `&&` or `|` continues it onto the next line.
    `complete_commands` is empty for an empty or comment-only program.
    """

    __match_args__ = ("complete_commands",)
    def __new__(cls, complete_commands: tuple[CompoundList, ...]) -> Self: ...
    @property
    def complete_commands(self) -> tuple[CompoundList, ...]: ...

@final
class CompoundList(_Node):
    """A sequence of and-or lists, each ended by a separator.

    Holds a complete command of a `Program` and the body of a compound
    command.
    """

    __match_args__ = ("items",)
    def __new__(cls, items: tuple[CompoundListItem, ...]) -> Self: ...
    @property
    def items(self) -> tuple[CompoundListItem, ...]: ...

@final
class CompoundListItem(_Node):
    """An and-or list and the separator that ends it."""

    __match_args__ = ("list", "separator")
    def __new__(cls, list: AndOrList, separator: SeparatorOperator) -> Self: ...  # noqa: A002
    @property
    def list(self) -> AndOrList: ...
    @property
    def separator(self) -> SeparatorOperator: ...

@final
class SeparatorOperator(_Node):
    """The separator that ends an item of a `CompoundList`.

    `Async` is `&`; `Sequence` is `;`, a newline, or no operator at all
    before the end of the list.
    """

    Async: ClassVar[SeparatorOperator]
    Sequence: ClassVar[SeparatorOperator]

@final
class AndOrList(_Node):
    """A pipeline followed by pipelines joined with `&&` or `||`.

    `additional` is empty when there is no operator.
    """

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
    """The `time` keyword before a pipeline.

    `loc` covers the keyword and its `-p` option, not the pipeline. With
    `sh_mode=True`, `time` is an ordinary command name instead.
    """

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
    """Commands joined with `|`, each one's output fed to the next one's input.

    `bang` is true for an odd number of leading `!`, each of which negates
    the exit status. `seq` is empty when no command follows the leading
    `!` or, unless `sh_mode=True`, `time`. `! time a` is not timed: it
    runs a command named `time`. `|&` also pipes standard error: the
    command before it gets an unlocated `2>&1` after its own redirections,
    in its suffix, its compound-command `redirects` or its function body's
    `redirects`.
    """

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
