"""Nodes, members and errors survive copy and process boundaries."""

import copy
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import ANY

import pytest

from brush_parser import _core as core
from tests._helpers import compound, first_command, pipeline, simple, word

NODES = [
    core.parse_program('a=(1 [k]=v); echo "h\u00e9llo $x" | wc'),
    core.parse_word('~bob/"$x"')[0],
    core.parse_parameter("x[1]"),
    compound("[[ -n x ]]", core.CompoundCommand.ExtendedTest),
    core.BraceExpressionMember.NumberSequence(1, 3, 1, 2),
    core.SourceSpan(core.SourcePosition(0, 1, 1), core.SourcePosition(1, 1, 2)),
    core.SeparatorOperator.Async,
]


def identity(value: object) -> object:
    return value


@pytest.fixture(scope="module")
def worker() -> Iterator[ProcessPoolExecutor]:
    with ProcessPoolExecutor(max_workers=1) as pool:
        yield pool


@pytest.mark.parametrize("node", NODES, ids=lambda node: type(node).__qualname__)
def test_copy_and_deepcopy_rebuild_an_equal_node(node):
    assert copy.copy(node) == node
    assert copy.deepcopy(node) == node


@pytest.mark.parametrize("node", NODES, ids=lambda node: type(node).__qualname__)
def test_node_crosses_a_process_boundary(worker, node):
    assert worker.submit(identity, node).result() == node


def test_member_comes_back_as_the_class_attribute(worker):
    member = core.SeparatorOperator.Async
    assert copy.deepcopy(member) is member
    assert worker.submit(identity, member).result() is member


def test_parse_error_with_position_propagates_from_a_worker(worker):
    with pytest.raises(core.ParseError) as caught:
        worker.submit(core.parse_program, "echo )").result()
    assert str(caught.value) == "syntax error at line 1 col 6"
    assert caught.value.position == core.SourcePosition(5, 1, 6)


def test_word_parse_error_propagates_from_a_worker(worker):
    with pytest.raises(core.WordParseError) as caught:
        worker.submit(core.parse_parameter, "${").result()
    assert caught.value.input == "${"


@pytest.mark.parametrize(
    "node",
    [core.SourcePosition(1, 1, 1), core.TildeExpr.Home(), core.SeparatorOperator.Async],
    ids=lambda node: type(node).__qualname__,
)
def test_foreign_operand_gets_the_reflected_comparison(node):
    assert node == ANY
    assert (node != ANY) is False
    assert [node] == [ANY]


def test_different_node_classes_compare_unequal():
    assert core.SourcePosition(1, 1, 1) != core.Word("x", None)
    assert core.TildeExpr.Home() != core.TildeExpr.WorkingDir()
    assert core.SourcePosition(1, 1, 1) != (1, 1, 1)


def test_sequences_are_tuples_materialised_once():
    parsed = core.parse_program("a | b")
    seq = parsed.complete_commands[0].items[0].list.first.seq
    assert isinstance(seq, tuple)
    assert parsed.complete_commands is parsed.complete_commands
    assert parsed.complete_commands[0].items[0].list.first.seq is seq


def test_structural_equality_and_inequality():
    left = core.parse_program("echo a")
    assert left == core.parse_program("echo a")
    assert left != core.parse_program("echo b")
    assert left != core.parse_program("echo  a")
    assert left != "echo a"
    assert word("a", 0) != core.Word("a", None)


def test_repr_names_class_and_fields():
    assert repr(word("hi", 5)) == (
        "Word(value='hi', loc=SourceSpan("
        "start=SourcePosition(index=5, line=1, column=6), "
        "end=SourcePosition(index=7, line=1, column=8)))"
    )
    assert repr(core.AndOr.And(pipeline(simple(core.Word("a", None))))) == (
        "AndOr.And(pipeline=Pipeline(timed=None, bang=False, seq=("
        "Command.Simple(command=SimpleCommand(prefix=None, "
        "word_or_name=Word(value='a', loc=None), suffix=None)),)))"
    )
    assert repr(core.SeparatorOperator.Async) == "SeparatorOperator.Async"
    assert repr(core.AssignmentValue.Array(((None, core.Word("1", None)),))) == (
        "AssignmentValue.Array(elements=((None, Word(value='1', loc=None)),))"
    )


def test_nodes_are_unhashable():
    with pytest.raises(TypeError):
        hash(core.Word("a", None))
    with pytest.raises(TypeError):
        hash(core.SeparatorOperator.Async)
    with pytest.raises(TypeError):
        hash(first_command("a"))


def test_nodes_are_frozen():
    node = core.Word("a", None)
    attribute = "value"
    with pytest.raises(AttributeError):
        setattr(node, attribute, "b")


def test_pieces_are_tuples_of_frozen_nodes():
    pieces = core.parse_word("a$b")
    assert isinstance(pieces, tuple)
    attribute = "start"
    with pytest.raises(AttributeError):
        setattr(pieces[0], attribute, 3)
    with pytest.raises(TypeError):
        hash(pieces[0])


ITEM = core.CommandPrefixOrSuffixItem.Word(core.Word("a", None))


@pytest.mark.parametrize("items", [(ITEM,), [ITEM]], ids=["tuple", "list"])
def test_sequence_fields_store_a_sequence_as_one_tuple(items):
    suffix = core.CommandSuffix(items)
    assert suffix.items == (ITEM,)
    assert suffix.items is suffix.items


@pytest.mark.parametrize("items", [[1], "ab", 5])
def test_sequence_fields_reject_other_values(items):
    with pytest.raises(TypeError):
        core.CommandSuffix(items)
