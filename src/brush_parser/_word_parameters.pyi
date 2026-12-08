from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._node import _Node

@final
class ParameterTestType(_Node):
    UnsetOrNull: ClassVar[ParameterTestType]
    Unset: ClassVar[ParameterTestType]

@disjoint_base
class Parameter(_Node):
    @final
    class Positional(Parameter):
        """`$N`, with `index` holding N and `$0` counting as 0."""

        __match_args__ = ("index",)
        def __new__(cls, index: int) -> Self: ...
        @property
        def index(self) -> int: ...

    @final
    class Special(Parameter):
        __match_args__ = ("parameter",)
        def __new__(cls, parameter: SpecialParameter) -> Self: ...
        @property
        def parameter(self) -> SpecialParameter: ...

    @final
    class Named(Parameter):
        __match_args__ = ("name",)
        def __new__(cls, name: str) -> Self: ...
        @property
        def name(self) -> str: ...

    @final
    class NamedWithIndex(Parameter):
        """`name[index]`."""

        __match_args__ = ("name", "index")
        def __new__(cls, name: str, index: str) -> Self: ...
        @property
        def name(self) -> str: ...
        @property
        def index(self) -> str: ...

    @final
    class NamedWithAllIndices(Parameter):
        """`name[@]` or `name[*]`."""

        __match_args__ = ("name", "concatenate")
        def __new__(cls, name: str, concatenate: bool) -> Self: ...
        @property
        def name(self) -> str: ...
        @property
        def concatenate(self) -> bool: ...

@disjoint_base
class SpecialParameter(_Node):
    @final
    class AllPositionalParameters(SpecialParameter):
        """`$@` or `$*`."""

        __match_args__ = ("concatenate",)
        def __new__(cls, concatenate: bool) -> Self: ...
        @property
        def concatenate(self) -> bool: ...

    @final
    class PositionalParameterCount(SpecialParameter):
        """`$#`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class LastExitStatus(SpecialParameter):
        """`$?`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class CurrentOptionFlags(SpecialParameter):
        """`$-`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ProcessId(SpecialParameter):
        """`$$`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class LastBackgroundProcessId(SpecialParameter):
        """`$!`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ShellName(SpecialParameter):
        """`$0`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

@final
class SubstringMatchKind(_Node):
    Prefix: ClassVar[SubstringMatchKind]
    Suffix: ClassVar[SubstringMatchKind]
    FirstOccurrence: ClassVar[SubstringMatchKind]
    Anywhere: ClassVar[SubstringMatchKind]

@disjoint_base
class ParameterTransformOp(_Node):
    """The `op` of a `${x@op}` transformation."""
    @final
    class CapitalizeInitial(ParameterTransformOp):
        """`@u`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ExpandEscapeSequences(ParameterTransformOp):
        """`@E`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class PossiblyQuoteWithArraysExpanded(ParameterTransformOp):
        """`@Q` on arrays / `@K`; `separate_words` is true for `@k`."""

        __match_args__ = ("separate_words",)
        def __new__(cls, separate_words: bool) -> Self: ...
        @property
        def separate_words(self) -> bool: ...

    @final
    class PromptExpand(ParameterTransformOp):
        """`@P`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class Quoted(ParameterTransformOp):
        """`@Q`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ToAssignmentLogic(ParameterTransformOp):
        """`@A`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ToAttributeFlags(ParameterTransformOp):
        """`@a`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ToLowerCase(ParameterTransformOp):
        """`@L`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...

    @final
    class ToUpperCase(ParameterTransformOp):
        """`@U`."""

        __match_args__ = ()
        def __new__(cls) -> Self: ...
