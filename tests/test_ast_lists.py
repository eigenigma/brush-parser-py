import pytest

from brush_parser import _core as core
from tests._helpers import (
    compound_list,
    file_write,
    list_item,
    pipeline,
    program,
    simple,
    span,
    span_between,
    word,
)

Item = core.CommandPrefixOrSuffixItem
ASYNC = core.SeparatorOperator.Async
SEQUENCE = core.SeparatorOperator.Sequence


def test_full_tree_for_a_simple_command():
    expected = program(
        list_item(
            pipeline(
                simple(
                    word("echo", 0),
                    Item.Word(word("hi", 5)),
                )
            )
        )
    )
    assert core.parse_program("echo hi") == expected


@pytest.mark.parametrize("text", ["", "# c\n", "\n\n"])
def test_empty_program_has_no_complete_commands(text):
    assert core.parse_program(text) == core.Program(())


def second_line_word(value: str, start: int) -> core.Word:
    """Word `value` at the start of line 2, char index `start`."""
    end = start + len(value)
    return core.Word(value, span_between((start, 2, 1), (end, 2, 1 + len(value))))


def test_newline_ends_a_complete_command():
    assert core.parse_program("a; b &\nc") == core.Program(
        (
            core.CompoundList(
                (
                    list_item(pipeline(simple(word("a", 0)))),
                    list_item(pipeline(simple(word("b", 3))), separator=ASYNC),
                )
            ),
            compound_list(simple(second_line_word("c", 7))),
        )
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "a &&\nb",
            list_item(
                pipeline(simple(word("a", 0))),
                core.AndOr.And(pipeline(simple(second_line_word("b", 5)))),
            ),
        ),
        (
            "a |\nb",
            list_item(pipeline(simple(word("a", 0)), simple(second_line_word("b", 4)))),
        ),
    ],
    ids=["and", "pipe"],
)
def test_trailing_operator_continues_a_complete_command(text, expected):
    assert core.parse_program(text) == program(expected)


@pytest.mark.parametrize(
    ("text", "separator"),
    [("a &", ASYNC), ("a;", SEQUENCE), ("a\n", SEQUENCE), ("a", SEQUENCE)],
    ids=["ampersand", "semicolon", "newline", "none"],
)
def test_separator_of_the_last_item(text, separator):
    expected = program(list_item(pipeline(simple(word("a", 0))), separator=separator))
    assert core.parse_program(text) == expected


@pytest.mark.parametrize(
    ("text", "additional"),
    [
        (
            "a && b || c",
            (
                core.AndOr.And(pipeline(simple(word("b", 5)))),
                core.AndOr.Or(pipeline(simple(word("c", 10)))),
            ),
        ),
        (
            "a && time b",
            (
                core.AndOr.And(
                    core.Pipeline(
                        core.PipelineTimed.Timed(span(5, 9)),
                        bang=False,
                        seq=(simple(word("b", 10)),),
                    )
                ),
            ),
        ),
    ],
    ids=["chain", "timed-additional"],
)
def test_and_or_list(text, additional):
    assert core.parse_program(text) == program(
        list_item(pipeline(simple(word("a", 0))), *additional)
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "time ! a | b",
            core.Pipeline(
                core.PipelineTimed.Timed(span(0, 4)),
                bang=True,
                seq=(simple(word("a", 7)), simple(word("b", 11))),
            ),
        ),
        (
            "time  -p a",
            core.Pipeline(
                core.PipelineTimed.TimedWithPosixOutput(span(0, 8)),
                bang=False,
                seq=(simple(word("a", 9)),),
            ),
        ),
        (
            "! a",
            core.Pipeline(None, bang=True, seq=(simple(word("a", 2)),)),
        ),
        (
            "time",
            core.Pipeline(core.PipelineTimed.Timed(span(0, 4)), bang=False, seq=()),
        ),
        ("!", core.Pipeline(None, bang=True, seq=())),
        ("! !", core.Pipeline(None, bang=False, seq=())),
        ("! ! a", core.Pipeline(None, bang=False, seq=(simple(word("a", 4)),))),
        (
            "! time a",
            core.Pipeline(
                None,
                bang=True,
                seq=(
                    simple(
                        word("time", 2),
                        Item.Word(word("a", 7)),
                    ),
                ),
            ),
        ),
    ],
    ids=[
        "timed-bang",
        "posix-timed",
        "bang",
        "bare-time",
        "bare-bang",
        "bare-double-bang",
        "double-bang",
        "bang-time",
    ],
)
def test_pipeline_bang_and_timing(text, expected):
    assert core.parse_program(text) == program(list_item(expected))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("time", simple(word("time", 0))),
        (
            "time -p",
            simple(word("time", 0), Item.Word(word("-p", 5))),
        ),
    ],
    ids=["time", "time-p"],
)
def test_time_is_a_command_name_in_sh_mode(text, expected):
    assert core.parse_program(text, sh_mode=True) == program(
        list_item(pipeline(expected))
    )


STDERR_TO_STDOUT = core.IoRedirect.File(
    2, core.IoFileRedirectKind.DuplicateOutput, core.IoFileRedirectTarget.Fd(1)
)


@pytest.mark.parametrize(
    ("text", "first"),
    [
        (
            "a >out |& b",
            simple(
                word("a", 0),
                Item.IoRedirect(file_write(None, word("out", 3))),
                Item.IoRedirect(STDERR_TO_STDOUT),
            ),
        ),
        (
            "(a) >out |& b",
            core.Command.Compound(
                core.CompoundCommand.Subshell(
                    core.SubshellCommand(
                        compound_list(simple(word("a", 1))), span(0, 3)
                    )
                ),
                core.RedirectList((file_write(None, word("out", 5)), STDERR_TO_STDOUT)),
            ),
        ),
        (
            "f() { a; } >out |& b",
            core.Command.Function(
                core.FunctionDefinition(
                    word("f", 0),
                    core.FunctionBody(
                        core.CompoundCommand.BraceGroup(
                            core.BraceGroupCommand(
                                compound_list(simple(word("a", 6))), span(4, 10)
                            )
                        ),
                        core.RedirectList(
                            (file_write(None, word("out", 12)), STDERR_TO_STDOUT)
                        ),
                    ),
                )
            ),
        ),
        (
            ">out |& b",
            core.Command.Simple(
                core.SimpleCommand(
                    core.CommandPrefix(
                        (Item.IoRedirect(file_write(None, word("out", 1))),)
                    ),
                    None,
                    core.CommandSuffix((Item.IoRedirect(STDERR_TO_STDOUT),)),
                )
            ),
        ),
    ],
    ids=["simple", "compound", "function", "nameless"],
)
def test_pipe_with_stderr_appends_a_redirect(text, first):
    second = simple(word("b", len(text) - 1))
    assert core.parse_program(text) == program(list_item(pipeline(first, second)))
