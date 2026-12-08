import pytest

from brush_parser import _core as core
from tests._helpers import named, piece

Sourced = core.WordPieceWithSource
Text = core.WordPiece.Text
Escape = core.WordPiece.EscapeSequence
DoubleQuoted = core.WordPiece.DoubleQuotedSequence
Backquoted = core.WordPiece.BackquotedCommandSubstitution
Tilde = core.WordPiece.TildeExpansion
Arithmetic = core.WordPiece.ArithmeticExpression


def test_plain_text():
    assert core.parse_word("abc") == (Sourced(Text("abc"), 0, 3),)


def test_offsets_slice_the_source():
    text = 'echo "h\u00e9llo $X" x'
    pieces = core.parse_word(text)
    inner = pieces[1].piece
    assert isinstance(inner, DoubleQuoted)
    assert [text[p.start : p.end] for p in pieces] == [
        "echo ",
        '"h\u00e9llo $X"',
        " x",
    ]
    assert [text[p.start : p.end] for p in inner.pieces] == ["h\u00e9llo ", "$X"]


def test_offsets_are_char_indices_into_the_word():
    assert core.parse_word('echo "h\u00e9llo $X" x') == (
        Sourced(Text("echo "), 0, 5),
        Sourced(
            DoubleQuoted(
                (Sourced(Text("h\u00e9llo "), 6, 12), Sourced(named("X"), 12, 14))
            ),
            5,
            15,
        ),
        Sourced(Text(" x"), 15, 17),
    )


def test_end_of_word_offset_after_multibyte_text():
    assert core.parse_word('"\u00e9" $x') == (
        Sourced(DoubleQuoted((Sourced(Text("\u00e9"), 1, 2),)), 0, 3),
        Sourced(Text(" "), 3, 4),
        Sourced(named("x"), 4, 6),
    )


def test_offsets_stay_char_indices_across_many_multibyte_pieces():
    assert core.parse_word("\u00e9$x" * 1000) == tuple(
        pieces
        for start in range(0, 3000, 3)
        for pieces in (
            Sourced(Text("\u00e9"), start, start + 1),
            Sourced(named("x"), start + 1, start + 3),
        )
    )


def test_quoting_forms():
    assert core.parse_word("a'b c'\\ d$'e\\n'") == (
        Sourced(Text("a"), 0, 1),
        Sourced(core.WordPiece.SingleQuotedText("b c"), 1, 6),
        Sourced(Escape("\\ "), 6, 8),
        Sourced(Text("d"), 8, 9),
        Sourced(core.WordPiece.AnsiCQuotedText("e\\n"), 9, 15),
    )


def test_ansi_c_quoted_escapes_stay_undecoded():
    assert piece("$'a\\'b'") == Sourced(core.WordPiece.AnsiCQuotedText("a\\'b"), 0, 7)


def test_gettext_double_quotes():
    assert piece('$"x $y"') == Sourced(
        core.WordPiece.GettextDoubleQuotedSequence(
            (Sourced(Text("x "), 2, 4), Sourced(named("y"), 4, 6))
        ),
        0,
        7,
    )


@pytest.mark.parametrize("text", ["\\ ", "\\$", "\\\n"])
def test_escape_sequence_keeps_its_backslash(text):
    assert piece(text) == Sourced(Escape(text), 0, 2)


def test_double_quotes_keep_unknown_escapes_as_text():
    assert piece('"a\\$b\\q"') == Sourced(
        DoubleQuoted(
            (
                Sourced(Text("a"), 1, 2),
                Sourced(Escape("\\$"), 2, 4),
                Sourced(Text("b\\q"), 4, 7),
            )
        ),
        0,
        8,
    )


@pytest.mark.parametrize("text", ["$", "~a@b"])
def test_text_that_starts_no_expansion(text):
    assert piece(text) == Sourced(Text(text), 0, len(text))


@pytest.mark.parametrize(
    ("text", "expr"),
    [
        ("~", core.TildeExpr.Home()),
        ("~+", core.TildeExpr.WorkingDir()),
        ("~-", core.TildeExpr.OldWorkingDir()),
        ("~+2", core.TildeExpr.NthDirFromTopOfDirStack(2, plus_used=True)),
        ("~3", core.TildeExpr.NthDirFromTopOfDirStack(3, plus_used=False)),
        ("~-2", core.TildeExpr.NthDirFromBottomOfDirStack(2)),
        ("~+0", core.TildeExpr.NthDirFromTopOfDirStack(0, plus_used=True)),
        ("~0", core.TildeExpr.NthDirFromTopOfDirStack(0, plus_used=False)),
        ("~-0", core.TildeExpr.NthDirFromBottomOfDirStack(0)),
        ("~99999999999999999999", core.TildeExpr.UserHome("99999999999999999999")),
    ],
)
def test_tilde_forms(text, expr):
    assert piece(text) == Sourced(Tilde(expr), 0, len(text))


def test_tilde_user_then_text():
    assert core.parse_word("~bob/x") == (
        Sourced(Tilde(core.TildeExpr.UserHome("bob")), 0, 4),
        Sourced(Text("/x"), 4, 6),
    )


def test_tilde_options():
    assert core.parse_word("~", tilde_expansion_at_word_start=False) == (
        Sourced(Text("~"), 0, 1),
    )
    assert core.parse_word("a:~b") == (Sourced(Text("a:~b"), 0, 4),)
    assert core.parse_word("a:~b", tilde_expansion_after_colon=True) == (
        Sourced(Text("a:"), 0, 2),
        Sourced(Tilde(core.TildeExpr.UserHome("b")), 2, 4),
    )


def test_substitutions_keep_unparsed_text():
    assert core.parse_word("$(ls -l)`date`$((1+2))") == (
        Sourced(core.WordPiece.CommandSubstitution("ls -l"), 0, 8),
        Sourced(Backquoted("date"), 8, 14),
        Sourced(Arithmetic(core.UnexpandedArithmeticExpr("1+2")), 14, 22),
    )


def test_substitutions_inside_double_quotes():
    assert piece('"`a`$(b)$((1))"') == Sourced(
        DoubleQuoted(
            (
                Sourced(Backquoted("a"), 1, 4),
                Sourced(core.WordPiece.CommandSubstitution("b"), 4, 8),
                Sourced(Arithmetic(core.UnexpandedArithmeticExpr("1")), 8, 14),
            )
        ),
        0,
        15,
    )


def test_legacy_arithmetic_brackets():
    assert piece("$[1+2]") == Sourced(
        Arithmetic(core.UnexpandedArithmeticExpr("1+2")), 0, 6
    )


@pytest.mark.parametrize(
    ("text", "command"),
    [
        ("`a\\`b`", "a`b"),
        ("`echo \\$x \\\\ \\a`", "echo $x \\ \\a"),
        ("`a\\\\`", "a\\\\"),
        ("`a\\\\\\\\`", "a\\\\"),
    ],
)
def test_backquoted_command_unescaping(text, command):
    assert piece(text) == Sourced(Backquoted(command), 0, len(text))


def test_command_substitution_keeps_backslashes():
    assert piece("$(echo \\$x)") == Sourced(
        core.WordPiece.CommandSubstitution("echo \\$x"), 0, 11
    )


def test_heredoc_treats_quotes_as_text():
    body = "a 'b' \"c\" $x"
    assert core.parse_heredoc(body) == (
        Sourced(Text("a 'b' \"c\" "), 0, 10),
        Sourced(named("x"), 10, 12),
    )
    assert core.parse_word(body) == (
        Sourced(Text("a "), 0, 2),
        Sourced(core.WordPiece.SingleQuotedText("b"), 2, 5),
        Sourced(Text(" "), 5, 6),
        Sourced(DoubleQuoted((Sourced(Text("c"), 7, 8),)), 6, 9),
        Sourced(Text(" "), 9, 10),
        Sourced(named("x"), 10, 12),
    )
