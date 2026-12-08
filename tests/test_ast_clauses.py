import pytest

from brush_parser import _core as core
from tests._helpers import (
    compound_command,
    compound_list,
    file_write,
    first_command,
    redirect_item,
    simple,
    span,
    word,
)


def do_group(start: int, end: int, command: core.Command) -> core.DoGroupCommand:
    return core.DoGroupCommand(compound_list(command), span(start, end))


def arithmetic(text: str) -> core.UnexpandedArithmeticExpr:
    return core.UnexpandedArithmeticExpr(text)


def test_arithmetic_for_clause():
    assert first_command("for ((i=0; i<3; i++)); do a; done") == compound_command(
        core.CompoundCommand.ArithmeticForClause(
            core.ArithmeticForClauseCommand(
                arithmetic("i=0"),
                arithmetic("i<3"),
                arithmetic("i++"),
                do_group(23, 33, simple(word("a", 26))),
                span(0, 33),
            )
        )
    )


@pytest.mark.parametrize(
    ("text", "body"),
    [
        ("for (( ; ; )); do a; done", do_group(15, 25, simple(word("a", 18)))),
        ("for ((;;)); do a; done", do_group(12, 22, simple(word("a", 15)))),
        ("for ((;;)) { a; }", do_group(11, 17, simple(word("a", 13)))),
    ],
)
def test_empty_arithmetic_for_parts_are_empty_expressions(text, body):
    blank = arithmetic("")
    assert first_command(text) == compound_command(
        core.CompoundCommand.ArithmeticForClause(
            core.ArithmeticForClauseCommand(
                blank, blank, blank, body, span(0, len(text))
            )
        )
    )


def test_omitted_condition_beside_populated_parts_with_brace_body():
    assert first_command("for ((i=0;;i++)) { a; }") == compound_command(
        core.CompoundCommand.ArithmeticForClause(
            core.ArithmeticForClauseCommand(
                arithmetic("i=0"),
                arithmetic(""),
                arithmetic("i++"),
                do_group(17, 23, simple(word("a", 19))),
                span(0, 23),
            )
        )
    )


def test_empty_arithmetic_for_part_keeps_its_newline():
    def position(index: int, line: int, column: int) -> core.SourcePosition:
        return core.SourcePosition(index, line, column)

    def line_two(start: int, end: int) -> core.SourceSpan:
        return core.SourceSpan(position(start, 2, start - 7), position(end, 2, end - 7))

    body = core.DoGroupCommand(
        compound_list(simple(core.Word("a", line_two(16, 17)))), line_two(13, 23)
    )
    assert first_command("for ((;\n;)); do a; done") == compound_command(
        core.CompoundCommand.ArithmeticForClause(
            core.ArithmeticForClauseCommand(
                arithmetic(""),
                arithmetic("\n"),
                arithmetic(""),
                body,
                core.SourceSpan(position(0, 1, 1), position(23, 2, 16)),
            )
        )
    )


def test_for_clause_values():
    assert first_command("for x in a b; do c; done") == compound_command(
        core.CompoundCommand.ForClause(
            core.ForClauseCommand(
                "x",
                (word("a", 9), word("b", 11)),
                do_group(14, 24, simple(word("c", 17))),
                span(0, 24),
            )
        )
    )


@pytest.mark.parametrize(
    ("text", "body_start"), [("for x; do c; done", 7), ("for x in; do c; done", 10)]
)
def test_for_clause_without_words_has_no_values(text, body_start):
    end = len(text)
    body = do_group(body_start, end, simple(word("c", body_start + 3)))
    assert first_command(text) == compound_command(
        core.CompoundCommand.ForClause(
            core.ForClauseCommand("x", None, body, span(0, end))
        )
    )


def case_clause(text: str, value: core.Word, *cases: core.CaseItem) -> core.Command:
    command = core.CaseClauseCommand(value, cases, span(0, len(text)))
    return compound_command(core.CompoundCommand.CaseClause(command))


def test_case_clause_items_and_post_actions():
    text = "case $x in a|b) echo;;& *) ;; c) ;& esac"
    assert first_command(text) == case_clause(
        text,
        word("$x", 5),
        core.CaseItem(
            (word("a", 11), word("b", 13)),
            compound_list(simple(word("echo", 16))),
            core.CaseItemPostAction.ContinueEvaluatingCases,
            span(11, 23),
        ),
        core.CaseItem(
            (word("*", 24),), None, core.CaseItemPostAction.ExitCase, span(24, 29)
        ),
        core.CaseItem(
            (word("c", 30),),
            None,
            core.CaseItemPostAction.UnconditionallyExecuteNextCaseItem,
            span(30, 35),
        ),
    )


def test_case_clause_without_items():
    text = "case x in esac"
    assert first_command(text) == case_clause(text, word("x", 5))


def test_case_item_span_starts_at_opening_parenthesis():
    text = "case x in (a) b;; esac"
    assert first_command(text) == case_clause(
        text,
        word("x", 5),
        core.CaseItem(
            (word("a", 11),),
            compound_list(simple(word("b", 14))),
            core.CaseItemPostAction.ExitCase,
            span(10, 17),
        ),
    )


def write_f(start: int) -> core.CommandPrefixOrSuffixItem:
    return redirect_item(file_write(None, word("f", start)))


@pytest.mark.parametrize(
    ("item", "cmd", "loc"),
    [
        ("a) b", compound_list(simple(word("b", 13))), span(10, 14)),
        ("a) b >f", compound_list(simple(word("b", 13), write_f(16))), span(10, 14)),
        ("a)", None, span(10, 12)),
        (
            "a) >f",
            compound_list(
                core.Command.Simple(
                    core.SimpleCommand(core.CommandPrefix((write_f(14),)), None, None)
                )
            ),
            None,
        ),
    ],
    ids=["command", "trailing-redirect", "no-command", "redirect-only"],
)
def test_last_case_item_without_terminator_exits_the_case(item, cmd, loc):
    text = f"case x in {item}\nesac"
    command = core.CaseClauseCommand(
        word("x", 5),
        (core.CaseItem((word("a", 10),), cmd, core.CaseItemPostAction.ExitCase, loc),),
        core.SourceSpan(
            core.SourcePosition(0, 1, 1), core.SourcePosition(len(text), 2, 5)
        ),
    )
    assert first_command(text) == compound_command(
        core.CompoundCommand.CaseClause(command)
    )


@pytest.mark.parametrize(
    ("terminator", "post_action"),
    [
        (";&", core.CaseItemPostAction.UnconditionallyExecuteNextCaseItem),
        (";;&", core.CaseItemPostAction.ContinueEvaluatingCases),
    ],
)
def test_posix_mode_accepts_fallthrough_terminators(terminator, post_action):
    text = f"case x in a) b{terminator} esac"
    assert first_command(text, posix_mode=True) == case_clause(
        text,
        word("x", 5),
        core.CaseItem(
            (word("a", 10),),
            compound_list(simple(word("b", 13))),
            post_action,
            span(10, 14 + len(terminator)),
        ),
    )


@pytest.mark.parametrize("terminator", [";&", ";;&"])
def test_sh_mode_rejects_fallthrough_terminators(terminator):
    with pytest.raises(core.ParseError):
        core.parse_program(f"case x in a) b{terminator} esac", sh_mode=True)


def test_if_clause_with_elif_and_else():
    text = "if a; then b; elif c; then d; else e; fi"
    assert first_command(text) == compound_command(
        core.CompoundCommand.IfClause(
            core.IfClauseCommand(
                compound_list(simple(word("a", 3))),
                compound_list(simple(word("b", 11))),
                (
                    core.ElseClause(
                        compound_list(simple(word("c", 19))),
                        compound_list(simple(word("d", 27))),
                    ),
                    core.ElseClause(None, compound_list(simple(word("e", 35)))),
                ),
                span(0, 40),
            )
        )
    )


def test_if_clause_without_else_spans_if_through_fi():
    assert first_command("if a; then b; fi; c") == compound_command(
        core.CompoundCommand.IfClause(
            core.IfClauseCommand(
                compound_list(simple(word("a", 3))),
                compound_list(simple(word("b", 11))),
                None,
                span(0, 16),
            )
        )
    )


@pytest.mark.parametrize(
    ("keyword", "variant"),
    [
        ("while", core.CompoundCommand.WhileClause),
        ("until", core.CompoundCommand.UntilClause),
    ],
)
def test_while_and_until_share_one_shape(keyword, variant):
    assert first_command(f"{keyword} a; do b; done") == compound_command(
        variant(
            core.WhileOrUntilClauseCommand(
                compound_list(simple(word("a", 6))),
                do_group(9, 19, simple(word("b", 12))),
                span(0, 19),
            )
        )
    )
