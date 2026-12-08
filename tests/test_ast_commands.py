import pytest

from brush_parser import _core as core
from tests._helpers import (
    compound_list,
    file_write,
    first_command,
    prefix_items,
    simple,
    simple_command,
    span,
    span_between,
    unlocated,
    word,
)

Item = core.CommandPrefixOrSuffixItem
Name = core.AssignmentName
Value = core.AssignmentValue
KEYED_ARRAY = Value.Array(((None, unlocated("1")), (unlocated("k"), unlocated("v"))))


def located_assignment_word(
    name: core.AssignmentName,
    value: core.AssignmentValue,
    word_value: str,
    loc: core.SourceSpan,
    *,
    append: bool = False,
) -> core.CommandPrefixOrSuffixItem:
    """`AssignmentWord` whose assignment and word `word_value` both cover `loc`."""
    return Item.AssignmentWord(
        core.Assignment(name, value, append=append, loc=loc), core.Word(word_value, loc)
    )


def assignment_word(
    name: core.AssignmentName,
    value: core.AssignmentValue,
    text: str,
    start: int,
    *,
    append: bool = False,
) -> core.CommandPrefixOrSuffixItem:
    """`AssignmentWord` whose assignment and word both cover `text` at `start`."""
    loc = span(start, start + len(text))
    return located_assignment_word(name, value, text, loc, append=append)


def scalar_assignment(
    name: str, value: str, start: int
) -> core.CommandPrefixOrSuffixItem:
    """`name=value` at `start`."""
    return assignment_word(
        Name.VariableName(name),
        Value.Scalar(unlocated(value)),
        f"{name}={value}",
        start,
    )


@pytest.mark.parametrize(
    ("text", "redirects"),
    [
        ("{ a; }", None),
        ("{ a; } >f", core.RedirectList((file_write(None, word("f", 8)),))),
    ],
    ids=["none", "unnumbered"],
)
def test_brace_group_redirects(text, redirects):
    assert first_command(text) == core.Command.Compound(
        core.CompoundCommand.BraceGroup(
            core.BraceGroupCommand(compound_list(simple(word("a", 2))), span(0, 6))
        ),
        redirects,
    )


def test_compound_command_carries_numbered_redirects():
    assert first_command("[[ -n x ]] 2>e") == core.Command.Compound(
        core.CompoundCommand.ExtendedTest(
            core.ExtendedTestExprCommand(
                core.ExtendedTestExpr.UnaryTest(
                    core.UnaryPredicate.StringHasNonZeroLength, word("x", 6)
                ),
                span(0, 10),
            )
        ),
        core.RedirectList(
            (
                core.IoRedirect.File(
                    2,
                    core.IoFileRedirectKind.Write,
                    core.IoFileRedirectTarget.Filename(word("e", 13)),
                ),
            )
        ),
    )


def test_function_definition():
    assert first_command("f() { a; }") == core.Command.Function(
        core.FunctionDefinition(
            word("f", 0),
            core.FunctionBody(
                core.CompoundCommand.BraceGroup(
                    core.BraceGroupCommand(
                        compound_list(simple(word("a", 6))), span(4, 10)
                    )
                ),
                None,
            ),
        )
    )


def test_simple_command_prefix_name_suffix():
    assert simple_command("A=1 cmd arg") == core.SimpleCommand(
        core.CommandPrefix((scalar_assignment("A", "1", 0),)),
        word("cmd", 4),
        core.CommandSuffix((Item.Word(word("arg", 8)),)),
    )


@pytest.mark.parametrize(
    ("text", "item"),
    [
        ("A=1", scalar_assignment("A", "1", 0)),
        (">f", Item.IoRedirect(file_write(None, word("f", 1)))),
    ],
    ids=["assignment", "redirect"],
)
def test_command_without_a_name(text, item):
    assert simple_command(text) == core.SimpleCommand(
        core.CommandPrefix((item,)), None, None
    )


def test_prefix_keeps_source_order():
    assert simple_command("A=1 >f B=2 cmd") == core.SimpleCommand(
        core.CommandPrefix(
            (
                scalar_assignment("A", "1", 0),
                Item.IoRedirect(file_write(None, word("f", 5))),
                scalar_assignment("B", "2", 7),
            )
        ),
        word("cmd", 11),
        None,
    )


def test_suffix_holds_assignment_words():
    assert first_command("echo a=1 b=(x) c") == simple(
        word("echo", 0),
        scalar_assignment("a", "1", 5),
        assignment_word(
            Name.VariableName("b"), Value.Array(((None, unlocated("x")),)), "b=(x)", 9
        ),
        Item.Word(word("c", 15)),
    )


@pytest.mark.parametrize("options", [{}, {"posix_mode": True}], ids=["bash", "posix"])
def test_process_substitutions(options):
    assert first_command("x >(y) <(z)", **options) == simple(
        word("x", 0),
        Item.ProcessSubstitution(
            core.ProcessSubstitutionKind.Write,
            core.SubshellCommand(compound_list(simple(word("y", 4))), span(3, 6)),
        ),
        Item.ProcessSubstitution(
            core.ProcessSubstitutionKind.Read,
            core.SubshellCommand(compound_list(simple(word("z", 9))), span(8, 11)),
        ),
    )


@pytest.mark.parametrize(
    ("text", "name", "value", "append"),
    [
        ("a=", Name.VariableName("a"), Value.Scalar(unlocated("")), False),
        (
            'a["k"]+=x',
            Name.ArrayElementName("a", '"k"'),
            Value.Scalar(unlocated("x")),
            True,
        ),
        ("a=()", Name.VariableName("a"), Value.Array(()), False),
        (
            "a+=(x)",
            Name.VariableName("a"),
            Value.Array(((None, unlocated("x")),)),
            True,
        ),
    ],
    ids=["empty", "quoted-index", "empty-array", "array-append"],
)
def test_assignment_names_values_and_append(text, name, value, append):
    assert prefix_items(text) == (assignment_word(name, value, text, 0, append=append),)


def test_assignments_without_a_name_all_stay_in_the_prefix():
    assert simple_command("a[1]=x b+=2 c=(1 [k]=v)") == core.SimpleCommand(
        core.CommandPrefix(
            (
                assignment_word(
                    Name.ArrayElementName("a", "1"),
                    Value.Scalar(unlocated("x")),
                    "a[1]=x",
                    0,
                ),
                assignment_word(
                    Name.VariableName("b"),
                    Value.Scalar(unlocated("2")),
                    "b+=2",
                    7,
                    append=True,
                ),
                assignment_word(Name.VariableName("c"), KEYED_ARRAY, "c=(1 [k]=v)", 12),
            )
        ),
        None,
        None,
    )


@pytest.mark.parametrize(
    ("text", "value", "rebuilt", "end"),
    [
        ("c=(1   [k]=v)", KEYED_ARRAY, "c=(1 [k]=v)", (13, 1, 14)),
        ("c=(1\n [k]=v\n)", KEYED_ARRAY, "c=(1 [k]=v)", (13, 3, 2)),
        ("c=( )", Value.Array(()), "c=()", (5, 1, 6)),
        (
            "c=('x  y' \"p\nq\"  z)",
            Value.Array(
                (
                    (None, unlocated("'x  y'")),
                    (None, unlocated('"p\nq"')),
                    (None, unlocated("z")),
                )
            ),
            "c=('x  y' \"p\nq\" z)",
            (19, 2, 7),
        ),
    ],
    ids=["blanks", "newlines", "empty", "quoted-elements"],
)
def test_array_assignment_word_value_is_rebuilt(text, value, rebuilt, end):
    assert prefix_items(text) == (
        located_assignment_word(
            Name.VariableName("c"), value, rebuilt, span_between((0, 1, 1), end)
        ),
    )


def test_spans_count_characters_after_multibyte_text():
    e = "\N{LATIN SMALL LETTER E WITH ACUTE}"
    assert simple_command(f"{e} {e}=1 a=({e} b) <(x)") == core.SimpleCommand(
        None,
        word(e, 0),
        core.CommandSuffix(
            (
                Item.Word(word(f"{e}=1", 2)),
                assignment_word(
                    Name.VariableName("a"),
                    Value.Array(((None, unlocated(e)), (None, unlocated("b")))),
                    f"a=({e} b)",
                    6,
                ),
                Item.ProcessSubstitution(
                    core.ProcessSubstitutionKind.Read,
                    core.SubshellCommand(
                        compound_list(simple(word("x", 16))), span(15, 18)
                    ),
                ),
            )
        ),
    )


@pytest.mark.parametrize(
    ("elements", "error", "message"),
    [
        (((None, "x"),), TypeError, "'str' object is not an instance of 'Word'"),
        (((None, []),), TypeError, "'list' object is not an instance of 'Word'"),
        (
            (("k", unlocated("w")),),
            TypeError,
            "'str' object is not an instance of 'Word'",
        ),
        (
            ([None, unlocated("w")],),
            TypeError,
            "'list' object is not an instance of 'tuple'",
        ),
        (
            (("a",),),
            ValueError,
            "expected tuple of length 2, but got tuple of length 1",
        ),
        (
            ((None, unlocated("w"), 3),),
            ValueError,
            "expected tuple of length 2, but got tuple of length 3",
        ),
    ],
    ids=["str-word", "list-word", "str-key", "list-pair", "one-item", "three-items"],
)
def test_array_elements_are_checked_as_word_pairs(elements, error, message):
    with pytest.raises(error) as raised:
        Value.Array(elements)
    assert str(raised.value) == message


def test_array_elements_are_stored_as_a_tuple_of_pairs():
    pair = (None, unlocated("w"))
    assert Value.Array((pair,)).elements == (pair,)
