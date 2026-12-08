from typing import Self, final

from typing_extensions import disjoint_base

from ._ast_words import UnexpandedArithmeticExpr
from ._node import _Node
from ._word_parameters import (
    Parameter,
    ParameterTestType,
    ParameterTransformOp,
    SubstringMatchKind,
)

@disjoint_base
class ParameterExpr(_Node):
    """Defaults, messages, patterns and replacements are unexpanded text.

    Every variant that names a parameter also carries `indirect`, true for
    the `${!x...}` forms.
    """
    @final
    class Parameter(ParameterExpr):
        """`$x` or `${x}`."""

        __match_args__ = ("parameter", "indirect")
        def __new__(cls, parameter: Parameter, indirect: bool) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...

    @final
    class UseDefaultValues(ParameterExpr):
        """`${x:-default}` / `${x-default}`."""

        __match_args__ = ("parameter", "indirect", "test_type", "default_value")
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            test_type: ParameterTestType,
            default_value: str | None,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def test_type(self) -> ParameterTestType: ...
        @property
        def default_value(self) -> str | None: ...

    @final
    class AssignDefaultValues(ParameterExpr):
        """`${x:=default}` / `${x=default}`."""

        __match_args__ = ("parameter", "indirect", "test_type", "default_value")
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            test_type: ParameterTestType,
            default_value: str | None,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def test_type(self) -> ParameterTestType: ...
        @property
        def default_value(self) -> str | None: ...

    @final
    class IndicateErrorIfNullOrUnset(ParameterExpr):
        """`${x:?message}` / `${x?message}`."""

        __match_args__ = ("parameter", "indirect", "test_type", "error_message")
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            test_type: ParameterTestType,
            error_message: str | None,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def test_type(self) -> ParameterTestType: ...
        @property
        def error_message(self) -> str | None: ...

    @final
    class UseAlternativeValue(ParameterExpr):
        """`${x:+alternative}` / `${x+alternative}`."""

        __match_args__ = ("parameter", "indirect", "test_type", "alternative_value")
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            test_type: ParameterTestType,
            alternative_value: str | None,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def test_type(self) -> ParameterTestType: ...
        @property
        def alternative_value(self) -> str | None: ...

    @final
    class ParameterLength(ParameterExpr):
        """`${#x}`."""

        __match_args__ = ("parameter", "indirect")
        def __new__(cls, parameter: Parameter, indirect: bool) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...

    @final
    class RemoveSmallestSuffixPattern(ParameterExpr):
        """`${x%pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class RemoveLargestSuffixPattern(ParameterExpr):
        """`${x%%pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class RemoveSmallestPrefixPattern(ParameterExpr):
        """`${x#pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class RemoveLargestPrefixPattern(ParameterExpr):
        """`${x##pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class Substring(ParameterExpr):
        """`${x:offset}` / `${x:offset:length}`."""

        __match_args__ = ("parameter", "indirect", "offset", "length")
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            offset: UnexpandedArithmeticExpr,
            length: UnexpandedArithmeticExpr | None,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def offset(self) -> UnexpandedArithmeticExpr: ...
        @property
        def length(self) -> UnexpandedArithmeticExpr | None: ...

    @final
    class Transform(ParameterExpr):
        """`${x@op}`."""

        __match_args__ = ("parameter", "indirect", "op")
        def __new__(
            cls, parameter: Parameter, indirect: bool, op: ParameterTransformOp
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def op(self) -> ParameterTransformOp: ...

    @final
    class UppercaseFirstChar(ParameterExpr):
        """`${x^pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class UppercasePattern(ParameterExpr):
        """`${x^^pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class LowercaseFirstChar(ParameterExpr):
        """`${x,pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class LowercasePattern(ParameterExpr):
        """`${x,,pattern}`."""

        __match_args__ = ("parameter", "indirect", "pattern")
        def __new__(
            cls, parameter: Parameter, indirect: bool, pattern: str | None
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str | None: ...

    @final
    class ReplaceSubstring(ParameterExpr):
        """`${x/pattern/replacement}` and its `#`, `%` and `//` forms."""

        __match_args__ = (
            "parameter",
            "indirect",
            "pattern",
            "replacement",
            "match_kind",
        )
        def __new__(
            cls,
            parameter: Parameter,
            indirect: bool,
            pattern: str,
            replacement: str | None,
            match_kind: SubstringMatchKind,
        ) -> Self: ...
        @property
        def parameter(self) -> Parameter: ...
        @property
        def indirect(self) -> bool: ...
        @property
        def pattern(self) -> str: ...
        @property
        def replacement(self) -> str | None: ...
        @property
        def match_kind(self) -> SubstringMatchKind: ...

    @final
    class VariableNames(ParameterExpr):
        """`${!prefix@}` / `${!prefix*}`."""

        __match_args__ = ("prefix", "concatenate")
        def __new__(cls, prefix: str, concatenate: bool) -> Self: ...
        @property
        def prefix(self) -> str: ...
        @property
        def concatenate(self) -> bool: ...

    @final
    class MemberKeys(ParameterExpr):
        """`${!name[@]}` / `${!name[*]}`."""

        __match_args__ = ("variable_name", "concatenate")
        def __new__(cls, variable_name: str, concatenate: bool) -> Self: ...
        @property
        def variable_name(self) -> str: ...
        @property
        def concatenate(self) -> bool: ...
