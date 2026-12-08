import pytest

from brush_parser import _core as core
from tests._helpers import expansion, narrow

X = core.Parameter.Named("x")
UNSET_OR_NULL = core.ParameterTestType.UnsetOrNull
UNSET = core.ParameterTestType.Unset

DIRECT_X = {"parameter": X, "indirect": False}
ONE = core.UnexpandedArithmeticExpr("1")

EXPRESSIONS = {
    "${!x}": core.ParameterExpr.Parameter(X, indirect=True),
    "${x:-d}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value="d"
    ),
    "${x-d}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET, default_value="d"
    ),
    "${x:=d}": core.ParameterExpr.AssignDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value="d"
    ),
    "${x:?m}": core.ParameterExpr.IndicateErrorIfNullOrUnset(
        **DIRECT_X, test_type=UNSET_OR_NULL, error_message="m"
    ),
    "${x:+a}": core.ParameterExpr.UseAlternativeValue(
        **DIRECT_X, test_type=UNSET_OR_NULL, alternative_value="a"
    ),
    "${#x}": core.ParameterExpr.ParameterLength(**DIRECT_X),
    "${x%p}": core.ParameterExpr.RemoveSmallestSuffixPattern(**DIRECT_X, pattern="p"),
    "${x%%p}": core.ParameterExpr.RemoveLargestSuffixPattern(**DIRECT_X, pattern="p"),
    "${x#p}": core.ParameterExpr.RemoveSmallestPrefixPattern(**DIRECT_X, pattern="p"),
    "${x##p}": core.ParameterExpr.RemoveLargestPrefixPattern(**DIRECT_X, pattern="p"),
    "${x:1}": core.ParameterExpr.Substring(**DIRECT_X, offset=ONE, length=None),
    "${x:1:2}": core.ParameterExpr.Substring(
        **DIRECT_X, offset=ONE, length=core.UnexpandedArithmeticExpr("2")
    ),
    "${x^p}": core.ParameterExpr.UppercaseFirstChar(**DIRECT_X, pattern="p"),
    "${x^^p}": core.ParameterExpr.UppercasePattern(**DIRECT_X, pattern="p"),
    "${x,p}": core.ParameterExpr.LowercaseFirstChar(**DIRECT_X, pattern="p"),
    "${x,,p}": core.ParameterExpr.LowercasePattern(**DIRECT_X, pattern="p"),
    "${x/p/r}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X,
        pattern="p",
        replacement="r",
        match_kind=core.SubstringMatchKind.FirstOccurrence,
    ),
    "${x//p/r}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X,
        pattern="p",
        replacement="r",
        match_kind=core.SubstringMatchKind.Anywhere,
    ),
    "${x/#p/r}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X,
        pattern="p",
        replacement="r",
        match_kind=core.SubstringMatchKind.Prefix,
    ),
    "${x/%p}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X,
        pattern="p",
        replacement=None,
        match_kind=core.SubstringMatchKind.Suffix,
    ),
    "${!pre@}": core.ParameterExpr.VariableNames("pre", concatenate=False),
    "${!pre*}": core.ParameterExpr.VariableNames("pre", concatenate=True),
    "${!arr[@]}": core.ParameterExpr.MemberKeys("arr", concatenate=False),
    "${!arr[*]}": core.ParameterExpr.MemberKeys("arr", concatenate=True),
}


@pytest.mark.parametrize(("text", "expr"), EXPRESSIONS.items())
def test_parameter_expressions(text, expr):
    assert expansion(text) == expr


def test_unit_variants_match_by_class_and_value():
    match narrow(expansion("$?"), core.ParameterExpr.Parameter).parameter:
        case core.Parameter.Special(parameter=core.SpecialParameter.LastExitStatus()):
            pass
        case _:
            pytest.fail("expected $?")
    match expansion("${x-d}"):
        case core.ParameterExpr.UseDefaultValues(
            test_type=core.ParameterTestType.Unset
        ):
            pass
        case _:
            pytest.fail("expected unset-only test")
