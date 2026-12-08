from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_compound import CompoundCommand, FunctionDefinition, SubshellCommand
from ._ast_redirects import IoRedirect, RedirectList
from ._ast_words import Word
from ._node import _Node
from ._source import SourceSpan

@disjoint_base
class Command(_Node):
    @final
    class Simple(Command):
        """An external program, builtin, function or similar."""

        __match_args__ = ("command",)
        def __new__(cls, command: SimpleCommand) -> Self: ...
        @property
        def command(self) -> SimpleCommand: ...

    @final
    class Compound(Command):
        __match_args__ = ("command", "redirects")
        def __new__(
            cls, command: CompoundCommand, redirects: RedirectList | None
        ) -> Self: ...
        @property
        def command(self) -> CompoundCommand: ...
        @property
        def redirects(self) -> RedirectList | None: ...

    @final
    class Function(Command):
        __match_args__ = ("definition",)
        def __new__(cls, definition: FunctionDefinition) -> Self: ...
        @property
        def definition(self) -> FunctionDefinition: ...

@final
class SimpleCommand(_Node):
    __match_args__ = ("prefix", "word_or_name", "suffix")
    def __new__(
        cls,
        prefix: CommandPrefix | None,
        word_or_name: Word | None,
        suffix: CommandSuffix | None,
    ) -> Self: ...
    @property
    def prefix(self) -> CommandPrefix | None: ...
    @property
    def word_or_name(self) -> Word | None: ...
    @property
    def suffix(self) -> CommandSuffix | None: ...

@final
class CommandPrefix(_Node):
    """Items before the command name: assignments and redirections."""

    __match_args__ = ("items",)
    def __new__(cls, items: tuple[CommandPrefixOrSuffixItem, ...]) -> Self: ...
    @property
    def items(self) -> tuple[CommandPrefixOrSuffixItem, ...]: ...

@final
class CommandSuffix(_Node):
    """Items after the command name: arguments, declarations and redirections."""

    __match_args__ = ("items",)
    def __new__(cls, items: tuple[CommandPrefixOrSuffixItem, ...]) -> Self: ...
    @property
    def items(self) -> tuple[CommandPrefixOrSuffixItem, ...]: ...

@final
class ProcessSubstitutionKind(_Node):
    Read: ClassVar[ProcessSubstitutionKind]
    Write: ClassVar[ProcessSubstitutionKind]

@disjoint_base
class CommandPrefixOrSuffixItem(_Node):
    @final
    class IoRedirect(CommandPrefixOrSuffixItem):
        __match_args__ = ("redirect",)
        def __new__(cls, redirect: IoRedirect) -> Self: ...
        @property
        def redirect(self) -> IoRedirect: ...

    @final
    class Word(CommandPrefixOrSuffixItem):
        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

    @final
    class AssignmentWord(CommandPrefixOrSuffixItem):
        """An assignment paired with the source word it parses from."""

        __match_args__ = ("assignment", "word")
        def __new__(cls, assignment: Assignment, word: Word) -> Self: ...
        @property
        def assignment(self) -> Assignment: ...
        @property
        def word(self) -> Word: ...

    @final
    class ProcessSubstitution(CommandPrefixOrSuffixItem):
        __match_args__ = ("kind", "command")
        def __new__(
            cls, kind: ProcessSubstitutionKind, command: SubshellCommand
        ) -> Self: ...
        @property
        def kind(self) -> ProcessSubstitutionKind: ...
        @property
        def command(self) -> SubshellCommand: ...

@final
class Assignment(_Node):
    __match_args__ = ("name", "value", "append", "loc")
    def __new__(
        cls, name: AssignmentName, value: AssignmentValue, append: bool, loc: SourceSpan
    ) -> Self: ...
    @property
    def name(self) -> AssignmentName: ...
    @property
    def value(self) -> AssignmentValue: ...
    @property
    def append(self) -> bool: ...
    @property
    def loc(self) -> SourceSpan: ...

@disjoint_base
class AssignmentName(_Node):
    @final
    class VariableName(AssignmentName):
        __match_args__ = ("name",)
        def __new__(cls, name: str) -> Self: ...
        @property
        def name(self) -> str: ...

    @final
    class ArrayElementName(AssignmentName):
        """`index` is the unexpanded index expression."""

        __match_args__ = ("name", "index")
        def __new__(cls, name: str, index: str) -> Self: ...
        @property
        def name(self) -> str: ...
        @property
        def index(self) -> str: ...

@disjoint_base
class AssignmentValue(_Node):
    @final
    class Scalar(AssignmentValue):
        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

    @final
    class Array(AssignmentValue):
        """`elements` holds `(key, word)` pairs.

        `key` is `None` for positional elements.
        """

        __match_args__ = ("elements",)
        def __new__(cls, elements: tuple[tuple[Word | None, Word], ...]) -> Self: ...
        @property
        def elements(self) -> tuple[tuple[Word | None, Word], ...]: ...
