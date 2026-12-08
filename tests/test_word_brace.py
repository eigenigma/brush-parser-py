import pytest

from brush_parser import _core as core

Text = core.BraceExpressionOrText.Text
Expr = core.BraceExpressionOrText.Expr
Child = core.BraceExpressionMember.Child
NumberSequence = core.BraceExpressionMember.NumberSequence
CharSequence = core.BraceExpressionMember.CharSequence


def test_nested_expressions_and_sequences():
    assert core.parse_brace_expansions("a{b,c{d,e}}f{1..5..2}{a..c}") == (
        Text("a"),
        Expr(
            (
                Child((Text("b"),)),
                Child(
                    (
                        Text("c"),
                        Expr((Child((Text("d"),)), Child((Text("e"),)))),
                    )
                ),
            )
        ),
        Text("f"),
        Expr((NumberSequence(1, 5, 2, None),)),
        Expr((CharSequence("a", "c", 1),)),
    )


def test_char_sequence_bounds_are_python_strings():
    expansions = core.parse_brace_expansions("{a..c}")
    assert expansions == (Expr((CharSequence("a", "c", 1),)),)
    match expansions[0]:
        case Expr(members=(CharSequence(start="a", end="c", increment=1),)):
            pass
        case _:
            pytest.fail("expected str bounds 'a' and 'c'")


@pytest.mark.parametrize(
    ("text", "start", "end", "zero_padded_width"),
    [
        ("{1..03}", 1, 3, 2),
        ("{-01..3}", -1, 3, 3),
        ("{+01..3}", 1, 3, None),
        ("{+01..05}", 1, 5, 3),
        ("{01..100}", 1, 100, 3),
        ("{1..3}", 1, 3, None),
    ],
)
def test_number_sequence_zero_padded_width(text, start, end, zero_padded_width):
    sequence = NumberSequence(start, end, 1, zero_padded_width)
    assert core.parse_brace_expansions(text) == (Expr((sequence,)),)


@pytest.mark.parametrize(
    ("text", "member"),
    [
        ("{a..c..0}", CharSequence("a", "c", 0)),
        ("{1..5..-2}", NumberSequence(1, 5, -2, None)),
    ],
)
def test_sequence_increment_is_kept_as_written(text, member):
    assert core.parse_brace_expansions(text) == (Expr((member,)),)


@pytest.mark.parametrize(
    ("text", "members"),
    [
        ("{a,}", (Child((Text("a"),)), Child((Text(""),)))),
        ("{,}", (Child((Text(""),)), Child((Text(""),)))),
        ("{${a,b},c}", (Child((Text("${a,b}"),)), Child((Text("c"),)))),
    ],
)
def test_expression_members(text, members):
    assert core.parse_brace_expansions(text) == (Expr(members),)


def test_text_keeps_quotes():
    assert core.parse_brace_expansions("'a'{b,\"c\"}") == (
        Text("'a'"),
        Expr((Child((Text("b"),)), Child((Text('"c"'),)))),
    )


def test_word_without_braces_is_a_single_text():
    assert core.parse_brace_expansions("plain") == (Text("plain"),)


@pytest.mark.parametrize(
    "text",
    [
        "{a}",
        "{a,b",
        "a{1..",
        "{a..9}",
        "{1..2..-9223372036854775808}",
        "{1..99999999999999999999}",
        "\\{c,d}",
    ],
)
def test_malformed_brace_expression_is_a_single_text(text):
    assert core.parse_brace_expansions(text) == (Text(text),)


def test_unterminated_outer_expression_keeps_a_complete_inner_one():
    assert core.parse_brace_expansions("{a,{x,y}") == (
        Text("{a,"),
        Expr((Child((Text("x"),)), Child((Text("y"),)))),
    )
