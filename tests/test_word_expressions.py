import pytest

from brush_parser import _core as core

X = core.Parameter.Named("x")
UNSET_OR_NULL = core.ParameterTestType.UnsetOrNull
UNSET = core.ParameterTestType.Unset
FIRST = core.SubstringMatchKind.FirstOccurrence

DIRECT_X = {"parameter": X, "indirect": False}
INDIRECT_X = {"parameter": X, "indirect": True}
ONE = core.UnexpandedArithmeticExpr("1")

EXPRESSIONS = {
    "${!x}": core.ParameterExpr.Parameter(X, indirect=True),
    "${x:-d}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value="d"
    ),
    "${x-d}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET, default_value="d"
    ),
    "${x:-}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value=""
    ),
    "${x:-$y}": core.ParameterExpr.UseDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value="$y"
    ),
    "${!x:-d}": core.ParameterExpr.UseDefaultValues(
        **INDIRECT_X, test_type=UNSET_OR_NULL, default_value="d"
    ),
    "${x:=d}": core.ParameterExpr.AssignDefaultValues(
        **DIRECT_X, test_type=UNSET_OR_NULL, default_value="d"
    ),
    "${x=d}": core.ParameterExpr.AssignDefaultValues(
        **DIRECT_X, test_type=UNSET, default_value="d"
    ),
    "${x:?m}": core.ParameterExpr.IndicateErrorIfNullOrUnset(
        **DIRECT_X, test_type=UNSET_OR_NULL, error_message="m"
    ),
    "${x?m}": core.ParameterExpr.IndicateErrorIfNullOrUnset(
        **DIRECT_X, test_type=UNSET, error_message="m"
    ),
    "${x:+a}": core.ParameterExpr.UseAlternativeValue(
        **DIRECT_X, test_type=UNSET_OR_NULL, alternative_value="a"
    ),
    "${x+a}": core.ParameterExpr.UseAlternativeValue(
        **DIRECT_X, test_type=UNSET, alternative_value="a"
    ),
    "${x:?}": core.ParameterExpr.IndicateErrorIfNullOrUnset(
        **DIRECT_X, test_type=UNSET_OR_NULL, error_message=""
    ),
    "${x:+}": core.ParameterExpr.UseAlternativeValue(
        **DIRECT_X, test_type=UNSET_OR_NULL, alternative_value=""
    ),
    "${#x}": core.ParameterExpr.ParameterLength(**DIRECT_X),
    "${x%p}": core.ParameterExpr.RemoveSmallestSuffixPattern(**DIRECT_X, pattern="p"),
    "${x%}": core.ParameterExpr.RemoveSmallestSuffixPattern(**DIRECT_X, pattern=""),
    "${x%%p}": core.ParameterExpr.RemoveLargestSuffixPattern(**DIRECT_X, pattern="p"),
    "${x#p}": core.ParameterExpr.RemoveSmallestPrefixPattern(**DIRECT_X, pattern="p"),
    "${x##p}": core.ParameterExpr.RemoveLargestPrefixPattern(**DIRECT_X, pattern="p"),
    "${x:1}": core.ParameterExpr.Substring(**DIRECT_X, offset=ONE, length=None),
    "${x:1:2}": core.ParameterExpr.Substring(
        **DIRECT_X, offset=ONE, length=core.UnexpandedArithmeticExpr("2")
    ),
    "${x:1:}": core.ParameterExpr.Substring(
        **DIRECT_X, offset=ONE, length=core.UnexpandedArithmeticExpr("")
    ),
    "${x^p}": core.ParameterExpr.UppercaseFirstChar(**DIRECT_X, pattern="p"),
    "${x^^p}": core.ParameterExpr.UppercasePattern(**DIRECT_X, pattern="p"),
    "${x^^}": core.ParameterExpr.UppercasePattern(**DIRECT_X, pattern=""),
    "${x,p}": core.ParameterExpr.LowercaseFirstChar(**DIRECT_X, pattern="p"),
    "${x,,p}": core.ParameterExpr.LowercasePattern(**DIRECT_X, pattern="p"),
    "${x/p/r}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X, pattern="p", replacement="r", match_kind=FIRST
    ),
    "${x/p/}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X, pattern="p", replacement="", match_kind=FIRST
    ),
    "${x/p}": core.ParameterExpr.ReplaceSubstring(
        **DIRECT_X, pattern="p", replacement=None, match_kind=FIRST
    ),
    "${!x/p/r}": core.ParameterExpr.ReplaceSubstring(
        **INDIRECT_X, pattern="p", replacement="r", match_kind=FIRST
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
    "${!#@Q}": core.ParameterExpr.Transform(
        core.Parameter.Special(core.SpecialParameter.PositionalParameterCount()),
        indirect=True,
        op=core.ParameterTransformOp.Quoted(),
    ),
    "${!pre@}": core.ParameterExpr.VariableNames("pre", concatenate=False),
    "${!pre*}": core.ParameterExpr.VariableNames("pre", concatenate=True),
    "${!arr[@]}": core.ParameterExpr.MemberKeys("arr", concatenate=False),
    "${!arr[*]}": core.ParameterExpr.MemberKeys("arr", concatenate=True),
}

TEXT = ["${4294967296}", "${!}", "${!#x}", "${#!x}"]

SH_MODE_TEXT = [
    "${x[1]}",
    "${x[@]}",
    "${!x}",
    "${x:1}",
    "${x^p}",
    "${x,p}",
    "${x/p/r}",
    "${x@Q}",
    "${!pre@}",
    "${!arr[@]}",
]

SH_MODE_EXPRESSIONS = {
    "${#x}": EXPRESSIONS["${#x}"],
    "${x%p}": EXPRESSIONS["${x%p}"],
    "${x:-d}": EXPRESSIONS["${x:-d}"],
    "${!#}": core.ParameterExpr.RemoveSmallestPrefixPattern(
        core.Parameter.Special(core.SpecialParameter.LastBackgroundProcessId()),
        indirect=False,
        pattern="",
    ),
    "${!#@Q}": core.ParameterExpr.RemoveSmallestPrefixPattern(
        core.Parameter.Special(core.SpecialParameter.LastBackgroundProcessId()),
        indirect=False,
        pattern="@Q",
    ),
}


def sourced(expr: core.ParameterExpr, text: str) -> tuple[core.WordPieceWithSource]:
    return (
        core.WordPieceWithSource(core.WordPiece.ParameterExpansion(expr), 0, len(text)),
    )


@pytest.mark.parametrize(("text", "expr"), EXPRESSIONS.items())
def test_parameter_expressions(text, expr):
    assert core.parse_word(text) == sourced(expr, text)


def unparsed(text: str) -> tuple[core.WordPieceWithSource, ...]:
    return (
        core.WordPieceWithSource(core.WordPiece.Text("$"), 0, 1),
        core.WordPieceWithSource(core.WordPiece.Text(text[1:]), 1, len(text)),
    )


@pytest.mark.parametrize("text", TEXT)
def test_braced_forms_that_parse_as_text(text):
    assert core.parse_word(text) == unparsed(text)


@pytest.mark.parametrize("text", SH_MODE_TEXT)
def test_sh_mode_leaves_bash_forms_as_text(text):
    assert core.parse_word(text, sh_mode=True) == unparsed(text)


def test_sh_mode_still_parses_an_expansion_inside_a_bash_form():
    assert core.parse_word("${x/p/$y}", sh_mode=True) == (
        core.WordPieceWithSource(core.WordPiece.Text("$"), 0, 1),
        core.WordPieceWithSource(core.WordPiece.Text("{x/p/"), 1, 6),
        core.WordPieceWithSource(
            core.WordPiece.ParameterExpansion(
                core.ParameterExpr.Parameter(core.Parameter.Named("y"), indirect=False)
            ),
            6,
            8,
        ),
        core.WordPieceWithSource(core.WordPiece.Text("}"), 8, 9),
    )


@pytest.mark.parametrize(("text", "expr"), SH_MODE_EXPRESSIONS.items())
def test_sh_mode_keeps_posix_forms_and_drops_indirection(text, expr):
    assert core.parse_word(text, sh_mode=True) == sourced(expr, text)
