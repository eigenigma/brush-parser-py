"""Variant classes behave as pyo3 complex-enum subclasses across the surface."""

import subprocess
import sys
from textwrap import dedent

import pytest

from brush_parser import _core as core
from tests._helpers import (
    compound,
    expansion,
    exported_classes,
    extended_test,
    first_command,
    narrow,
    suffix_items,
    variant_classes,
)

# PyO3 gives simple enums __int__ independently of their member attributes.
SIMPLE_ENUMS = tuple(cls for cls in exported_classes() if "__int__" in vars(cls))


def enum_classes() -> list[type]:
    return [cls for cls in exported_classes() if variant_classes(cls)]


@pytest.mark.parametrize("cls", enum_classes(), ids=lambda cls: cls.__name__)
def test_every_variant_is_a_final_subclass_with_match_args(cls):
    for variant in variant_classes(cls):
        assert variant.__qualname__ == f"{cls.__name__}.{variant.__name__}"
        assert variant.__module__ == "brush_parser._core"
        assert isinstance(vars(variant)["__match_args__"], tuple)
        assert variant.__hash__ is None
        with pytest.raises(TypeError):
            type("Sub", (variant,), {})


@pytest.mark.parametrize("cls", enum_classes(), ids=lambda cls: cls.__name__)
def test_base_class_cannot_be_instantiated(cls):
    with pytest.raises(TypeError):
        cls()


@pytest.mark.parametrize("cls", SIMPLE_ENUMS, ids=lambda cls: cls.__name__)
def test_simple_enum_members_are_instances(cls):
    members = {
        name: member for name, member in vars(cls).items() if not name.startswith("_")
    }
    assert members
    for attribute, member in members.items():
        assert isinstance(member, cls), attribute
        assert member == getattr(cls, attribute)
        assert member.__hash__ is None
    assert len({repr(member) for member in members.values()}) == len(members)


def test_simple_enum_members_from_program_parsing_are_class_members():
    parsed = core.parse_program("a &").complete_commands[0].items[0]
    assert parsed.separator is core.SeparatorOperator.Async

    substitution, redirect = suffix_items("cat <(x) >out")
    process = narrow(substitution, core.CommandPrefixOrSuffixItem.ProcessSubstitution)
    assert process.kind is core.ProcessSubstitutionKind.Read
    output = narrow(redirect, core.CommandPrefixOrSuffixItem.IoRedirect).redirect
    assert narrow(output, core.IoRedirect.File).kind is core.IoFileRedirectKind.Write

    case = compound("case x in x) ;; esac", core.CompoundCommand.CaseClause)
    assert case.command.cases[0].post_action is core.CaseItemPostAction.ExitCase

    test = extended_test("[[ -n x && a -eq b ]]")
    conjunction = narrow(test.expr, core.ExtendedTestExpr.And)
    unary = narrow(conjunction.left, core.ExtendedTestExpr.UnaryTest)
    binary = narrow(conjunction.right, core.ExtendedTestExpr.BinaryTest)
    assert unary.predicate is core.UnaryPredicate.StringHasNonZeroLength
    assert binary.predicate is core.BinaryPredicate.ArithmeticEqualTo


def test_simple_enum_members_from_word_parsing_are_class_members():
    default = narrow(expansion("${x:-d}"), core.ParameterExpr.UseDefaultValues)
    assert default.test_type is core.ParameterTestType.UnsetOrNull
    replacement = narrow(expansion("${x//a/b}"), core.ParameterExpr.ReplaceSubstring)
    assert replacement.match_kind is core.SubstringMatchKind.Anywhere


def test_first_parse_uses_original_member_after_class_attribute_is_rebound():
    script = dedent("""\
        from brush_parser import SeparatorOperator, parse_program

        original = SeparatorOperator.Async
        SeparatorOperator.Async = SeparatorOperator.Sequence
        parsed = parse_program("a &").complete_commands[0].items[0].separator
        assert parsed is original
        assert parsed is not SeparatorOperator.Async
        """)
    completed = subprocess.run(
        [sys.executable, "-c", script], check=False, capture_output=True, text=True
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_isinstance_after_construction_and_parsing():
    built = core.AndOr.And(core.Pipeline(None, bang=False, seq=()))
    assert isinstance(built, core.AndOr)
    assert isinstance(built, core.AndOr.And)
    assert not isinstance(built, core.AndOr.Or)
    parsed = core.parse_program("a && b").complete_commands[0].items[0]
    assert isinstance(parsed.list.additional[0], core.AndOr.And)


def test_match_positional_and_keyword_patterns():
    node = core.IoRedirect.File(
        2,
        core.IoFileRedirectKind.DuplicateOutput,
        core.IoFileRedirectTarget.Duplicate(core.Word("1", None)),
    )
    match node:
        case core.IoRedirect.File(fd, kind, core.IoFileRedirectTarget.Duplicate(word)):
            assert (fd, kind, word.value) == (
                2,
                core.IoFileRedirectKind.DuplicateOutput,
                "1",
            )
        case _:
            pytest.fail("positional pattern did not match")
    match node:
        case core.IoRedirect.File(target=core.IoFileRedirectTarget.Duplicate(word=w)):
            assert w.value == "1"
        case _:
            pytest.fail("keyword pattern did not match")


def test_empty_variants_match_and_compare():
    assert core.TildeExpr.Home() == core.TildeExpr.Home()
    assert core.TildeExpr.Home() != core.TildeExpr.WorkingDir()
    match core.TildeExpr.Home():
        case core.TildeExpr.Home():
            pass
        case _:
            pytest.fail("empty variant did not match")


def test_match_on_variant_class():
    match first_command("echo hi"):
        case core.Command.Simple(command=core.SimpleCommand(word_or_name=name)):
            assert name is not None
            assert name.value == "echo"
        case _:
            pytest.fail("expected Command.Simple")


def test_variant_classes_are_subclasses():
    command = first_command("echo")
    assert isinstance(command, core.Command)
    assert isinstance(command, core.Command.Simple)
    assert type(command).__qualname__ == "Command.Simple"
    assert core.Command.Simple.__match_args__ == ("command",)
    assert core.Word.__match_args__ == ("value", "loc")
