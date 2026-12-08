from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_compound import CompoundCommand, FunctionDefinition, SubshellCommand
from ._ast_redirects import IoRedirect, RedirectList
from ._ast_words import Word
from ._node import _Node
from ._source import SourceSpan

@disjoint_base
class Command(_Node):
    """One command of a pipeline."""

    @final
    class Simple(Command):
        """A command name with its arguments, or assignments and redirections alone."""

        __match_args__ = ("command",)
        def __new__(cls, command: SimpleCommand) -> Self: ...
        @property
        def command(self) -> SimpleCommand: ...

    @final
    class Compound(Command):
        """A compound command and the redirections that follow it.

        `redirects` is `None` when there are none; a following `|&` adds
        an unlocated `2>&1`.
        """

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
        """A function definition."""

        __match_args__ = ("definition",)
        def __new__(cls, definition: FunctionDefinition) -> Self: ...
        @property
        def definition(self) -> FunctionDefinition: ...

@final
class SimpleCommand(_Node):
    """Prefix items, a command name and suffix items.

    `word_or_name` is `None` for a command made only of assignments and
    redirections; `prefix` and `suffix` are `None` when empty.
    """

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
    """Items after the command name.

    Words, assignment words, redirections and process substitutions. A
    command with no name has a suffix only for the `2>&1` that `|&` adds.
    """

    __match_args__ = ("items",)
    def __new__(cls, items: tuple[CommandPrefixOrSuffixItem, ...]) -> Self: ...
    @property
    def items(self) -> tuple[CommandPrefixOrSuffixItem, ...]: ...

@final
class ProcessSubstitutionKind(_Node):
    """The direction of a process substitution.

    `Read` is `<(...)`; `Write` is `>(...)`.
    """

    Read: ClassVar[ProcessSubstitutionKind]
    Write: ClassVar[ProcessSubstitutionKind]

@disjoint_base
class CommandPrefixOrSuffixItem(_Node):
    """One item of a `CommandPrefix` or a `CommandSuffix`."""

    @final
    class IoRedirect(CommandPrefixOrSuffixItem):
        """A redirection."""

        __match_args__ = ("redirect",)
        def __new__(cls, redirect: IoRedirect) -> Self: ...
        @property
        def redirect(self) -> IoRedirect: ...

    @final
    class Word(CommandPrefixOrSuffixItem):
        """A word that is not an assignment."""

        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

    @final
    class AssignmentWord(CommandPrefixOrSuffixItem):
        """An assignment and the word it is parsed from.

        `word.loc` covers the assignment in the source. For an array
        assignment `word.value` is rebuilt from the parsed elements joined
        with single spaces: newlines and blanks between elements are gone,
        text inside an element is kept.
        """

        __match_args__ = ("assignment", "word")
        def __new__(cls, assignment: Assignment, word: Word) -> Self: ...
        @property
        def assignment(self) -> Assignment: ...
        @property
        def word(self) -> Word: ...

    @final
    class ProcessSubstitution(CommandPrefixOrSuffixItem):
        """`<(...)` or `>(...)`.

        `command.loc` starts at the `(`, not at the `<` or `>`.
        """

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
    """`name=value` or `name+=value`.

    `append` is true for `+=`. `loc` covers the whole assignment.
    """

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
    """The target of an assignment."""

    @final
    class VariableName(AssignmentName):
        """A variable name."""

        __match_args__ = ("name",)
        def __new__(cls, name: str) -> Self: ...
        @property
        def name(self) -> str: ...

    @final
    class ArrayElementName(AssignmentName):
        """`name[index]`.

        `index` is the unexpanded index text, quotes included.
        """

        __match_args__ = ("name", "index")
        def __new__(cls, name: str, index: str) -> Self: ...
        @property
        def name(self) -> str: ...
        @property
        def index(self) -> str: ...

@disjoint_base
class AssignmentValue(_Node):
    """The value of an assignment; every word in it has `loc` set to `None`."""

    @final
    class Scalar(AssignmentValue):
        """A single word, empty for `name=`."""

        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

    @final
    class Array(AssignmentValue):
        """A parenthesised array, `name=(...)`.

        `elements` holds `(key, word)` pairs.

        `key` is `None` for positional elements.
        """

        __match_args__ = ("elements",)
        def __new__(cls, elements: tuple[tuple[Word | None, Word], ...]) -> Self: ...
        @property
        def elements(self) -> tuple[tuple[Word | None, Word], ...]: ...
