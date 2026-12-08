import pytest

from brush_parser import _core as core
from tests._helpers import compound, first_command, narrow, span, word


@pytest.mark.parametrize(
    ("text", "variant"),
    [
        ("(( x ))", core.CompoundCommand.Arithmetic),
        ("for (( ; ; )); do a; done", core.CompoundCommand.ArithmeticForClause),
        ("{ a; }", core.CompoundCommand.BraceGroup),
        ("( a )", core.CompoundCommand.Subshell),
        ("for x in a; do b; done", core.CompoundCommand.ForClause),
        ("case x in a) ;; esac", core.CompoundCommand.CaseClause),
        ("if a; then b; fi", core.CompoundCommand.IfClause),
        ("while a; do b; done", core.CompoundCommand.WhileClause),
        ("until a; do b; done", core.CompoundCommand.UntilClause),
        ("coproc a", core.CompoundCommand.Coprocess),
        ("[[ -n x ]]", core.CompoundCommand.ExtendedTest),
    ],
)
def test_compound_command_variants(text, variant):
    assert isinstance(compound(text, variant), variant)


def test_arithmetic_command():
    command = compound("(( x+1 ))", core.CompoundCommand.Arithmetic).command
    assert command == core.ArithmeticCommand(
        core.UnexpandedArithmeticExpr("x+1"), span(0, 9)
    )


def test_brace_group_and_subshell():
    group = compound("{ a; }", core.CompoundCommand.BraceGroup).command
    assert group.loc == span(0, 6)
    first = narrow(group.list.items[0].list.first.seq[0], core.Command.Simple)
    assert first.command.word_or_name == word("a", 2)

    subshell = compound("( a )", core.CompoundCommand.Subshell).command
    assert subshell.loc == span(0, 5)


def test_nested_subshell():
    outer = compound("( ( echo nested ) )", core.CompoundCommand.Subshell).command
    assert outer.loc == span(0, 19)
    nested = narrow(outer.list.items[0].list.first.seq[0], core.Command.Compound)
    inner = narrow(nested.command, core.CompoundCommand.Subshell).command
    assert inner.loc == span(2, 17)


def test_coprocess_with_and_without_name():
    unnamed = compound("coproc a", core.CompoundCommand.Coprocess).command
    assert unnamed.name is None
    assert isinstance(unnamed.body, core.Command.Simple)
    assert unnamed.loc == span(0, 8)

    named = compound("coproc n { a; }", core.CompoundCommand.Coprocess).command
    assert named.name == word("n", 7)
    assert isinstance(named.body, core.Command.Compound)


def test_function_body_is_a_compound_command_with_redirects():
    command = narrow(first_command("f() { a; } >o"), core.Command.Function)
    body = command.definition.body
    assert body == core.FunctionBody(body.command, body.redirects)
    assert isinstance(body.command, core.CompoundCommand.BraceGroup)
    assert body.redirects is not None
    redirect = narrow(body.redirects.items[0], core.IoRedirect.File)
    assert redirect.target == core.IoFileRedirectTarget.Filename(word("o", 12))


def test_function_body_can_be_an_extended_test():
    command = narrow(first_command("f() [[ -n x ]]"), core.Command.Function)
    body = command.definition.body
    test = narrow(body.command, core.CompoundCommand.ExtendedTest).command
    assert test.loc == span(4, 14)
    assert body.redirects is None


def test_function_definition_bodies():
    brace = narrow(first_command("function f { a; }"), core.Command.Function)
    assert brace.definition.fname == word("f", 9)
    assert isinstance(brace.definition.body.command, core.CompoundCommand.BraceGroup)
    assert brace.definition.body.redirects is None

    subshell = narrow(first_command("f() ( a ) 2>e"), core.Command.Function)
    assert subshell.definition.fname == word("f", 0)
    assert isinstance(subshell.definition.body.command, core.CompoundCommand.Subshell)
    redirects = subshell.definition.body.redirects
    assert redirects is not None
    assert narrow(redirects.items[0], core.IoRedirect.File).fd == 2
