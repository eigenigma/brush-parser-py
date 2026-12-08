"""Positions index the `str` handed to `parse_program`, by char and not by byte."""

import pytest

from brush_parser import _core as core
from tests._helpers import narrow, simple_command, suffix_items

E_ACUTE = "\u00e9"
CJK = "\u65e5\u672c\u8a9e"
EMOJI = "\U0001f600"


def argument(text: str, index: int) -> core.Word:
    item = narrow(suffix_items(text)[index], core.CommandPrefixOrSuffixItem.Word)
    return item.word


def assert_span(
    text: str, word: core.Word, start: tuple[int, int, int], end: tuple[int, int, int]
) -> None:
    loc = core.SourceSpan(core.SourcePosition(*start), core.SourcePosition(*end))
    assert word.loc == loc
    assert text[loc.start.index : loc.end.index] == word.value


def test_word_after_multibyte_text_on_the_same_line():
    text = f"echo {E_ACUTE} x"
    assert_span(text, argument(text, 1), (7, 1, 8), (8, 1, 9))


def test_word_after_multibyte_text_on_an_earlier_line():
    text = f"# caf{E_ACUTE} {CJK}\nls -l\n"
    name = simple_command(text).word_or_name
    assert name is not None
    assert_span(text, name, (11, 2, 1), (13, 2, 3))


def test_word_holding_multibyte_text():
    text = f"echo {EMOJI} na{E_ACUTE}ve{CJK} y"
    assert_span(text, argument(text, 1), (7, 1, 8), (15, 1, 16))
    assert_span(text, argument(text, 2), (16, 1, 17), (17, 1, 18))


@pytest.mark.parametrize(
    ("text", "message", "position"),
    [
        (f"echo {E_ACUTE} )", "syntax error at line 1 col 8", (7, 1, 8)),
        (
            f"echo {EMOJI}\necho {E_ACUTE} )",
            "syntax error at line 2 col 8",
            (14, 2, 8),
        ),
        (
            f"echo {E_ACUTE} $(",
            "unterminated expansion (detected near line 1 col 10)",
            (9, 1, 10),
        ),
    ],
)
def test_error_position_after_multibyte_text(text, message, position):
    with pytest.raises(core.ParseError) as caught:
        core.parse_program(text)
    assert str(caught.value) == message
    assert caught.value.position == core.SourcePosition(*position)


def test_word_while_a_here_document_is_pending_keeps_the_upstream_start():
    text = f"cat {E_ACUTE} <<EOF {E_ACUTE}{E_ACUTE} b\nx\nEOF\n"
    word = argument(text, 2)
    assert word.value == E_ACUTE * 2
    assert word.loc == core.SourceSpan(
        core.SourcePosition(11, 1, 12), core.SourcePosition(14, 1, 15)
    )


def test_source_positions():
    parsed = core.parse_program("true;\n  echo hi")
    second = parsed.complete_commands[1].items[0].list.first.seq[0]
    suffix = narrow(second, core.Command.Simple).command.suffix
    assert suffix is not None
    name = narrow(suffix.items[0], core.CommandPrefixOrSuffixItem.Word).word
    assert name.loc == core.SourceSpan(
        core.SourcePosition(13, 2, 8), core.SourcePosition(15, 2, 10)
    )
