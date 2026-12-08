from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_commands import ProcessSubstitutionKind
from ._ast_compound import SubshellCommand
from ._ast_words import Word
from ._node import _Node

@final
class RedirectList(_Node):
    """Redirections in source order."""

    __match_args__ = ("items",)
    def __new__(cls, items: tuple[IoRedirect, ...]) -> Self: ...
    @property
    def items(self) -> tuple[IoRedirect, ...]: ...

@disjoint_base
class IoRedirect(_Node):
    """One redirection.

    `fd` is `None` unless the source spells a descriptor out; `|&` adds
    `2>&1` with `fd=2` to the command on its left. Upstream records no
    location for redirections.
    """
    @final
    class File(IoRedirect):
        """`[fd]` followed by an `IoFileRedirectKind` operator and its target."""

        __match_args__ = ("fd", "kind", "target")
        def __new__(
            cls, fd: int | None, kind: IoFileRedirectKind, target: IoFileRedirectTarget
        ) -> Self: ...
        @property
        def fd(self) -> int | None: ...
        @property
        def kind(self) -> IoFileRedirectKind: ...
        @property
        def target(self) -> IoFileRedirectTarget: ...

    @final
    class HereDocument(IoRedirect):
        """`[fd]<<` or `[fd]<<-` followed by a here-document."""

        __match_args__ = ("fd", "document")
        def __new__(cls, fd: int | None, document: IoHereDocument) -> Self: ...
        @property
        def fd(self) -> int | None: ...
        @property
        def document(self) -> IoHereDocument: ...

    @final
    class HereString(IoRedirect):
        """`[fd]<<< word`; `sh_mode=True` rejects it."""

        __match_args__ = ("fd", "word")
        def __new__(cls, fd: int | None, word: Word) -> Self: ...
        @property
        def fd(self) -> int | None: ...
        @property
        def word(self) -> Word: ...

    @final
    class OutputAndError(IoRedirect):
        """`&> target`, or `&>> target` when `append` is true.

        With `sh_mode=True`, `&` ends the command instead.
        """

        __match_args__ = ("target", "append")
        def __new__(cls, target: Word, append: bool) -> Self: ...
        @property
        def target(self) -> Word: ...
        @property
        def append(self) -> bool: ...

@final
class IoFileRedirectKind(_Node):
    """The operator of a file redirection.

    `Read` is `<`, `Write` is `>`, `Append` is `>>`, `ReadAndWrite` is `<>`,
    `Clobber` is `>|`, `DuplicateInput` is `<&`, and `DuplicateOutput` is
    `>&`.
    """

    Read: ClassVar[IoFileRedirectKind]
    Write: ClassVar[IoFileRedirectKind]
    Append: ClassVar[IoFileRedirectKind]
    ReadAndWrite: ClassVar[IoFileRedirectKind]
    Clobber: ClassVar[IoFileRedirectKind]
    DuplicateInput: ClassVar[IoFileRedirectKind]
    DuplicateOutput: ClassVar[IoFileRedirectKind]

@disjoint_base
class IoFileRedirectTarget(_Node):
    """What a file redirection reads from or writes to."""
    @final
    class Filename(IoFileRedirectTarget):
        """A filename."""

        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

    @final
    class Fd(IoFileRedirectTarget):
        """A literal descriptor; only the `2>&1` that `|&` adds holds one."""

        __match_args__ = ("fd",)
        def __new__(cls, fd: int) -> Self: ...
        @property
        def fd(self) -> int: ...

    @final
    class ProcessSubstitution(IoFileRedirectTarget):
        """`<(list)` or `>(list)`; `sh_mode=True` rejects it."""

        __match_args__ = ("kind", "command")
        def __new__(
            cls, kind: ProcessSubstitutionKind, command: SubshellCommand
        ) -> Self: ...
        @property
        def kind(self) -> ProcessSubstitutionKind: ...
        @property
        def command(self) -> SubshellCommand: ...

    @final
    class Duplicate(IoFileRedirectTarget):
        """The word after `<&` or `>&`.

        It expands to a filename, a descriptor, `-` to close `fd`, or a
        descriptor followed by `-` to move it.
        """

        __match_args__ = ("word",)
        def __new__(cls, word: Word) -> Self: ...
        @property
        def word(self) -> Word: ...

@final
class IoHereDocument(_Node):
    """A here-document body and its delimiter.

    `remove_tabs` is true for `<<-`. `requires_expansion` is true when no
    part of `here_end` is quoted or escaped, so the body undergoes
    expansion. `doc.loc` runs through the delimiter line.
    """

    __match_args__ = ("remove_tabs", "requires_expansion", "here_end", "doc")
    def __new__(
        cls, remove_tabs: bool, requires_expansion: bool, here_end: Word, doc: Word
    ) -> Self: ...
    @property
    def remove_tabs(self) -> bool: ...
    @property
    def requires_expansion(self) -> bool: ...
    @property
    def here_end(self) -> Word: ...
    @property
    def doc(self) -> Word: ...
