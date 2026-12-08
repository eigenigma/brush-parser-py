from brush_parser import _core as core
from tests._helpers import (
    list_item,
    narrow,
    pipeline,
    program,
    simple,
    span,
    word,
)


def test_full_tree_for_a_simple_command():
    expected = program(
        list_item(
            pipeline(
                simple(
                    word("echo", 0),
                    core.CommandPrefixOrSuffixItem.Word(word("hi", 5)),
                )
            )
        )
    )
    assert core.parse_program("echo hi") == expected


def test_separators_and_newlines():
    parsed = core.parse_program("a; b &\nc")
    first, second = parsed.complete_commands
    assert [item.separator for item in first.items] == [
        core.SeparatorOperator.Sequence,
        core.SeparatorOperator.Async,
    ]
    assert [item.separator for item in second.items] == [
        core.SeparatorOperator.Sequence
    ]


def test_and_or_chain():
    parsed = core.parse_program("a && b || c")
    and_or = parsed.complete_commands[0].items[0].list
    assert and_or.first == pipeline(simple(word("a", 0)))
    assert and_or.additional == (
        core.AndOr.And(pipeline(simple(word("b", 5)))),
        core.AndOr.Or(pipeline(simple(word("c", 10)))),
    )


def test_pipeline_bang_and_timing():
    parsed = core.parse_program("time ! a | b")
    pipe = parsed.complete_commands[0].items[0].list.first
    assert pipe.timed == core.PipelineTimed.Timed(span(0, 4))
    assert pipe.bang is True
    names = [
        narrow(command, core.Command.Simple).command.word_or_name
        for command in pipe.seq
    ]
    assert names == [word("a", 7), word("b", 11)]

    posix = core.parse_program("time -p a").complete_commands[0].items[0].list.first
    assert posix.timed == core.PipelineTimed.TimedWithPosixOutput(span(0, 7))
    assert posix.bang is False
