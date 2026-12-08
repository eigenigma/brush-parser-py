from collections.abc import Callable

import pytest

from brush_parser import _core as core
from tests._helpers import E_ACUTE


@pytest.mark.parametrize("error", [core.ParseError, core.WordParseError])
def test_errors_are_value_errors(error):
    assert issubclass(error, ValueError)


def test_error_near_a_token_carries_its_position():
    with pytest.raises(core.ParseError) as caught:
        core.parse_program("echo )")
    assert str(caught.value) == "syntax error at line 1 col 6"
    assert caught.value.position == core.SourcePosition(5, 1, 6)


@pytest.mark.parametrize("text", ["echo (", "if"])
def test_error_at_end_of_input_has_no_position(text):
    with pytest.raises(core.ParseError) as caught:
        core.parse_program(text)
    assert str(caught.value) == "syntax error at end of input"
    assert caught.value.position is None


CLOSING_QUOTE = "expected one of \"\\'\", [^'\\'']"
CLOSING_BACKQUOTE = 'expected one of "\\\\", "`", [^\'`\']'
CLOSING_DOUBLE_QUOTE = (
    'expected one of "$(", "$((", "$[", "\\"", "\\\\", "`", [^\'\\"\']'
)


def nested_substitutions(depth: int) -> str:
    return "echo " + "$(" * depth + "x" + ")" * depth


@pytest.mark.parametrize(
    ("text", "inner", "position"),
    [
        ("echo $(", "unterminated expansion", (7, 1, 8)),
        ("cat << ", "missing here-document tag at end of input", (7, 1, 8)),
        ("echo 'x", "unterminated single quote at 1,6", (7, 1, 8)),
        ('echo "x', "unterminated double quote at 1,6", (7, 1, 8)),
        ("echo `x", "unterminated backquote near 1,6", (7, 1, 8)),
        (
            "cat <<EOF\nx\n",
            "unterminated here document; tag(s) `EOF` declared at 1,10",
            (12, 3, 1),
        ),
        (
            nested_substitutions(33),
            "expansions nested too deeply (limit: 32)",
            (71, 1, 72),
        ),
    ],
)
def test_tokenizer_error_is_positioned_where_the_tokenizer_stopped(
    text, inner, position
):
    index, line, column = position
    with pytest.raises(core.ParseError) as caught:
        core.parse_program(text)
    assert str(caught.value) == f"{inner} (detected near line {line} col {column})"
    assert caught.value.position == core.SourcePosition(index, line, column)


def test_tokenizer_accepts_the_nesting_limit():
    core.parse_program(nested_substitutions(32))


@pytest.mark.parametrize(
    ("parse", "word", "kind", "position", "expected"),
    [
        (core.parse_word, f"{E_ACUTE}{E_ACUTE}'", "word", "1:4", CLOSING_QUOTE),
        (core.parse_word, "a\n'", "word", "2:2", CLOSING_QUOTE),
        (core.parse_heredoc, "`", "word", "1:2", CLOSING_BACKQUOTE),
        (core.parse_parameter, "${", "parameter", "1:2", "expected EOF"),
        (
            core.parse_brace_expansions,
            f"{E_ACUTE}'",
            "for brace expansion:",
            "1:3",
            CLOSING_QUOTE,
        ),
        (
            core.parse_brace_expansions,
            '{a,"}',
            "for brace expansion:",
            "1:6",
            CLOSING_DOUBLE_QUOTE,
        ),
    ],
)
def test_word_parse_error_names_the_input_and_the_char_position(
    parse: Callable[[str], object], word: str, kind: str, position: str, expected: str
):
    with pytest.raises(core.WordParseError) as caught:
        parse(word)
    assert str(caught.value) == (
        f"failed to parse {kind} '{word}': error at {position}: {expected}"
    )
    assert caught.value.input == word


def test_hand_built_errors_lack_the_raised_attributes():
    assert not hasattr(core.ParseError("x"), "position")
    assert not hasattr(core.WordParseError("x"), "input")
