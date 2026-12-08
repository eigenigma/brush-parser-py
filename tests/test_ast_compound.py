from brush_parser import _core as core
from tests._helpers import (
    brace_group,
    compound_command,
    compound_list,
    file_write,
    first_command,
    redirect_item,
    simple,
    span,
    word,
    word_item,
)


def subshell(start: int, end: int, *commands: core.Command) -> core.Command:
    return compound_command(
        core.CompoundCommand.Subshell(
            core.SubshellCommand(compound_list(*commands), span(start, end))
        )
    )


def function(
    fname: core.Word,
    command: core.CompoundCommand,
    *redirects: core.IoRedirect,
) -> core.Command:
    redirect_list = core.RedirectList(redirects) if redirects else None
    return core.Command.Function(
        core.FunctionDefinition(fname, core.FunctionBody(command, redirect_list))
    )


def test_arithmetic_command():
    assert first_command("(( x+1 ))") == compound_command(
        core.CompoundCommand.Arithmetic(
            core.ArithmeticCommand(core.UnexpandedArithmeticExpr("x+1"), span(0, 9))
        )
    )


def test_brace_group():
    assert first_command("{ a; }") == compound_command(
        brace_group(0, 6, simple(word("a", 2)))
    )


def test_subshell():
    assert first_command("( a )") == subshell(0, 5, simple(word("a", 2)))


def test_nested_subshell():
    inner = subshell(2, 17, simple(word("echo", 4), word_item("nested", 9)))
    assert first_command("( ( echo nested ) )") == subshell(0, 19, inner)


def test_double_parenthesis_closed_apart_is_a_nested_subshell():
    inner = subshell(1, 4, simple(word("a", 2)))
    assert first_command("((a) )") == subshell(0, 6, inner)


def test_coprocess_without_name_runs_a_simple_command():
    assert first_command("coproc n a") == compound_command(
        core.CompoundCommand.Coprocess(
            core.CoprocessCommand(
                None, simple(word("n", 7), word_item("a", 9)), span(0, 10)
            )
        )
    )


def test_coprocess_span_stops_before_simple_command_redirects():
    body = simple(word("a", 7), redirect_item(file_write(None, word("o", 10))))
    assert first_command("coproc a >o") == compound_command(
        core.CompoundCommand.Coprocess(core.CoprocessCommand(None, body, span(0, 8)))
    )


def test_named_coprocess_owns_compound_body_redirects():
    body = core.Command.Compound(
        brace_group(9, 15, simple(word("a", 11))),
        core.RedirectList((file_write(2, word("e", 18)),)),
    )
    assert first_command("coproc n { a; } 2>e") == compound_command(
        core.CompoundCommand.Coprocess(
            core.CoprocessCommand(word("n", 7), body, span(0, 15))
        )
    )


def test_function_body_carries_its_redirects():
    assert first_command("f() { a; } >o") == function(
        word("f", 0),
        brace_group(4, 10, simple(word("a", 6))),
        file_write(None, word("o", 12)),
    )


def test_function_body_can_be_a_subshell():
    shell = core.CompoundCommand.Subshell(
        core.SubshellCommand(compound_list(simple(word("a", 6))), span(4, 9))
    )
    assert first_command("f() ( a ) 2>e") == function(
        word("f", 0), shell, file_write(2, word("e", 12))
    )


def test_function_body_can_be_an_extended_test():
    test = core.CompoundCommand.ExtendedTest(
        core.ExtendedTestExprCommand(
            core.ExtendedTestExpr.UnaryTest(
                core.UnaryPredicate.StringHasNonZeroLength, word("x", 10)
            ),
            span(4, 14),
        )
    )
    assert first_command("f() [[ -n x ]]") == function(word("f", 0), test)


def test_function_keyword_forms_locate_the_name_only():
    def keyword_function(start: int, end: int) -> core.Command:
        group = brace_group(start, end, simple(word("a", start + 2)))
        return function(word("f", 9), group)

    assert first_command("function f { a; }") == keyword_function(11, 17)
    assert first_command("function f() { a; }") == keyword_function(13, 19)
