"""`Word.value` is tokenizer output, so piece offsets are not source offsets."""

import pytest

from brush_parser import _core as core
from tests._helpers import (
    compound,
    compound_list,
    extended_test,
    narrow,
    simple,
    span,
    span_between,
    suffix_items,
    unlocated,
    word,
)


def test_line_continuation_is_dropped_from_word_value():
    [item] = suffix_items("echo a\\\nb")
    ab = core.Word("ab", span_between((5, 1, 6), (9, 2, 2)))
    assert item == core.CommandPrefixOrSuffixItem.Word(ab)
    assert core.parse_word(ab.value) == (
        core.WordPieceWithSource(core.WordPiece.Text("ab"), 0, 2),
    )
    assert core.parse_word("a\\\nb") == (
        core.WordPieceWithSource(core.WordPiece.Text("a"), 0, 1),
        core.WordPieceWithSource(core.WordPiece.EscapeSequence("\\\n"), 1, 3),
        core.WordPieceWithSource(core.WordPiece.Text("b"), 3, 4),
    )


@pytest.mark.parametrize(
    ("text", "value"),
    [("'a\\\nb'", "'a\\\nb'"), ('"a\\\nb"', '"ab"')],
    ids=["single-quoted-kept", "double-quoted-removed"],
)
def test_quoted_backslash_newline(text, value):
    assert suffix_items(f"echo {text}") == (
        core.CommandPrefixOrSuffixItem.Word(
            core.Word(value, span_between((5, 1, 6), (11, 2, 3)))
        ),
    )


def test_heredoc_tabs_are_removed_from_body_value():
    [item] = suffix_items("cat <<-EOF\n\tx\nEOF\n")
    redirect = narrow(item, core.CommandPrefixOrSuffixItem.IoRedirect).redirect
    body = narrow(redirect, core.IoRedirect.HereDocument).document.doc
    assert body == core.Word("x\n", span_between((11, 2, 1), (18, 4, 1)))
    assert core.parse_heredoc(body.value) == (
        core.WordPieceWithSource(core.WordPiece.Text("x\n"), 0, 2),
    )


def test_regex_operand_has_no_location():
    assert extended_test("[[ a =~ (x  y)|z ]]") == core.ExtendedTestExprCommand(
        core.ExtendedTestExpr.BinaryTest(
            core.BinaryPredicate.StringMatchesRegex,
            word("a", 3),
            unlocated("(x y)|z"),
        ),
        span(0, 19),
    )


TWO_LINE_ARITHMETIC = span_between((0, 1, 1), (12, 2, 6))


@pytest.mark.parametrize(
    ("text", "expr", "loc"),
    [
        ("(( a  +\t b ))", "a + b", span(0, 13)),
        ('(( a"  "b ))', 'a"  "b', span(0, 12)),
        ("(( ))", "", span(0, 5)),
        ("((1 + $(echo  2)))", "1 + $(echo  2)", span(0, 18)),
        ('(( "1\\\n2" ))', '"12"', TWO_LINE_ARITHMETIC),
        ("(( '1\\\n2' ))", "'1\\\n2'", TWO_LINE_ARITHMETIC),
    ],
    ids=[
        "blanks",
        "quoted",
        "empty",
        "command-substitution",
        "double-quoted-continuation",
        "single-quoted-continuation",
    ],
)
def test_arithmetic_command_text_is_rejoined_from_tokens(text, expr, loc):
    assert compound(text, core.CompoundCommand.Arithmetic) == (
        core.CompoundCommand.Arithmetic(
            core.ArithmeticCommand(core.UnexpandedArithmeticExpr(expr), loc)
        )
    )


def test_arithmetic_for_clauses_are_collapsed():
    clause = compound(
        "for (( i  = 0 ; i\t<  3 ; i++ )); do :; done",
        core.CompoundCommand.ArithmeticForClause,
    )
    body = compound_list(simple(word(":", 36)))
    assert clause == core.CompoundCommand.ArithmeticForClause(
        core.ArithmeticForClauseCommand(
            core.UnexpandedArithmeticExpr("i = 0"),
            core.UnexpandedArithmeticExpr("i < 3"),
            core.UnexpandedArithmeticExpr("i++"),
            core.DoGroupCommand(body, span(33, 43)),
            span(0, 43),
        )
    )


@pytest.mark.parametrize(
    ("text", "piece"),
    [
        (
            "$(( 1 +  2 ))",
            core.WordPiece.ArithmeticExpression(
                core.UnexpandedArithmeticExpr(" 1 +  2 ")
            ),
        ),
        (
            "${x: 1  :  2}",
            core.WordPiece.ParameterExpansion(
                core.ParameterExpr.Substring(
                    core.Parameter.Named("x"),
                    indirect=False,
                    offset=core.UnexpandedArithmeticExpr(" 1  "),
                    length=core.UnexpandedArithmeticExpr("  2"),
                )
            ),
        ),
    ],
    ids=["arithmetic-expansion", "substring"],
)
def test_arithmetic_text_inside_a_word_is_verbatim(text, piece):
    assert core.parse_word(text) == (core.WordPieceWithSource(piece, 0, len(text)),)
