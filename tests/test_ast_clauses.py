import pytest

from brush_parser import _core as core
from tests._helpers import compound, narrow, span, word


def test_arithmetic_for_clause():
    loop = core.CompoundCommand.ArithmeticForClause
    command = compound("for ((i=0; i<3; i++)); do a; done", loop).command
    assert command.initializer == core.UnexpandedArithmeticExpr("i=0")
    assert command.condition == core.UnexpandedArithmeticExpr("i<3")
    assert command.updater == core.UnexpandedArithmeticExpr("i++")
    assert command.body.loc == span(23, 33)
    assert command.loc == span(0, 33)


@pytest.mark.parametrize(
    "text", ["for (( ; ; )); do a; done", "for ((;;)); do a; done"]
)
def test_empty_arithmetic_for_clause(text):
    command = compound(text, core.CompoundCommand.ArithmeticForClause).command
    blank = core.UnexpandedArithmeticExpr("")
    assert command.initializer == blank
    assert command.condition == blank
    assert command.updater == blank


def test_for_clause_values():
    command = compound("for x in a b; do c; done", core.CompoundCommand.ForClause)
    assert command.command.variable_name == "x"
    assert command.command.values == (word("a", 9), word("b", 11))
    assert isinstance(command.command.body, core.DoGroupCommand)

    positional = compound("for x; do c; done", core.CompoundCommand.ForClause)
    assert positional.command.values is None


def test_case_clause_items_and_post_actions():
    text = "case $x in a|b) echo;;& *) ;; c) ;& esac"
    command = compound(text, core.CompoundCommand.CaseClause).command
    assert command.value == word("$x", 5)
    first, second, third = command.cases
    assert first.patterns == (word("a", 11), word("b", 13))
    assert first.cmd is not None
    assert first.post_action == core.CaseItemPostAction.ContinueEvaluatingCases
    assert second.patterns == (word("*", 24),)
    assert second.cmd is None
    assert second.post_action == core.CaseItemPostAction.ExitCase
    assert (
        third.post_action == core.CaseItemPostAction.UnconditionallyExecuteNextCaseItem
    )
    assert third.loc == span(30, 35)


def test_if_clause_with_elif_and_else():
    text = "if a; then b; elif c; then d; else e; fi"
    command = compound(text, core.CompoundCommand.IfClause).command
    assert isinstance(command.condition, core.CompoundList)
    assert isinstance(command.then, core.CompoundList)
    assert command.elses is not None
    elif_clause, else_clause = command.elses
    assert elif_clause.condition is not None
    assert else_clause.condition is None
    plain = compound("if a; then b; fi", core.CompoundCommand.IfClause)
    assert plain.command.elses is None


def test_if_clause_span_runs_from_if_through_fi():
    text = "if a; then b; fi; c"
    loc = compound(text, core.CompoundCommand.IfClause).command.loc
    assert loc == span(0, 16)
    assert text[loc.start.index : loc.end.index] == "if a; then b; fi"


def test_while_and_until_share_one_shape():
    loop = compound("until a; do b; done", core.CompoundCommand.UntilClause).command
    assert isinstance(loop, core.WhileOrUntilClauseCommand)
    condition = narrow(loop.condition.items[0].list.first.seq[0], core.Command.Simple)
    assert condition.command.word_or_name == word("a", 6)
    assert loop.body.loc == span(9, 19)
    assert loop.loc == span(0, 19)
