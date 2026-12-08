import pytest

from brush_parser import _core as core
from tests._helpers import extended_test, first_command, simple, span, word, word_item

UNARY = {
    "-e": core.UnaryPredicate.FileExists,
    "-a": core.UnaryPredicate.FileExists,
    "-b": core.UnaryPredicate.FileExistsAndIsBlockSpecialFile,
    "-c": core.UnaryPredicate.FileExistsAndIsCharSpecialFile,
    "-d": core.UnaryPredicate.FileExistsAndIsDir,
    "-f": core.UnaryPredicate.FileExistsAndIsRegularFile,
    "-g": core.UnaryPredicate.FileExistsAndIsSetgid,
    "-h": core.UnaryPredicate.FileExistsAndIsSymlink,
    "-L": core.UnaryPredicate.FileExistsAndIsSymlink,
    "-k": core.UnaryPredicate.FileExistsAndHasStickyBit,
    "-p": core.UnaryPredicate.FileExistsAndIsFifo,
    "-r": core.UnaryPredicate.FileExistsAndIsReadable,
    "-s": core.UnaryPredicate.FileExistsAndIsNotZeroLength,
    "-t": core.UnaryPredicate.FdIsOpenTerminal,
    "-u": core.UnaryPredicate.FileExistsAndIsSetuid,
    "-w": core.UnaryPredicate.FileExistsAndIsWritable,
    "-x": core.UnaryPredicate.FileExistsAndIsExecutable,
    "-G": core.UnaryPredicate.FileExistsAndOwnedByEffectiveGroupId,
    "-N": core.UnaryPredicate.FileExistsAndModifiedSinceLastRead,
    "-O": core.UnaryPredicate.FileExistsAndOwnedByEffectiveUserId,
    "-S": core.UnaryPredicate.FileExistsAndIsSocket,
    "-o": core.UnaryPredicate.ShellOptionEnabled,
    "-v": core.UnaryPredicate.ShellVariableIsSetAndAssigned,
    "-R": core.UnaryPredicate.ShellVariableIsSetAndNameRef,
    "-z": core.UnaryPredicate.StringHasZeroLength,
    "-n": core.UnaryPredicate.StringHasNonZeroLength,
}

BINARY = {
    "-ef": core.BinaryPredicate.FilesReferToSameDeviceAndInodeNumbers,
    "-nt": core.BinaryPredicate.LeftFileIsNewerOrExistsWhenRightDoesNot,
    "-ot": core.BinaryPredicate.LeftFileIsOlderOrDoesNotExistWhenRightDoes,
    "==": core.BinaryPredicate.StringExactlyMatchesPattern,
    "=": core.BinaryPredicate.StringExactlyMatchesPattern,
    "!=": core.BinaryPredicate.StringDoesNotExactlyMatchPattern,
    "<": core.BinaryPredicate.LeftSortsBeforeRight,
    ">": core.BinaryPredicate.LeftSortsAfterRight,
    "-eq": core.BinaryPredicate.ArithmeticEqualTo,
    "-ne": core.BinaryPredicate.ArithmeticNotEqualTo,
    "-lt": core.BinaryPredicate.ArithmeticLessThan,
    "-le": core.BinaryPredicate.ArithmeticLessThanOrEqualTo,
    "-gt": core.BinaryPredicate.ArithmeticGreaterThan,
    "-ge": core.BinaryPredicate.ArithmeticGreaterThanOrEqualTo,
}


def expr(text: str) -> core.ExtendedTestExpr:
    return extended_test(text).expr


def non_empty(value: str, start: int) -> core.ExtendedTestExpr:
    return core.ExtendedTestExpr.UnaryTest(
        core.UnaryPredicate.StringHasNonZeroLength, word(value, start)
    )


def test_command_spans_the_brackets():
    assert extended_test("[[ -n x ]]; y") == core.ExtendedTestExprCommand(
        non_empty("x", 6), span(0, 10)
    )


def test_command_spans_the_brackets_across_lines():
    def position(index: int, line: int, column: int) -> core.SourcePosition:
        return core.SourcePosition(index, line, column)

    operand = core.Word("x", core.SourceSpan(position(6, 2, 4), position(7, 2, 5)))
    assert extended_test("[[\n-n x\n]]") == core.ExtendedTestExprCommand(
        core.ExtendedTestExpr.UnaryTest(
            core.UnaryPredicate.StringHasNonZeroLength, operand
        ),
        core.SourceSpan(position(0, 1, 1), position(10, 3, 3)),
    )


def test_bare_word_tests_for_non_empty_string():
    assert expr("[[ x ]]") == non_empty("x", 3)


@pytest.mark.parametrize(("operator", "predicate"), UNARY.items())
def test_unary_predicates(operator, predicate):
    assert expr(f"[[ {operator} x ]]") == core.ExtendedTestExpr.UnaryTest(
        predicate, word("x", 4 + len(operator))
    )


@pytest.mark.parametrize(("operator", "predicate"), BINARY.items())
def test_binary_predicates(operator, predicate):
    assert expr(f"[[ a {operator} 'b' ]]") == core.ExtendedTestExpr.BinaryTest(
        predicate, word("a", 3), word("'b'", 6 + len(operator))
    )


def test_test_builtin_is_a_simple_command():
    assert first_command("test a = b") == simple(
        word("test", 0), word_item("a", 5), word_item("=", 7), word_item("b", 9)
    )


@pytest.mark.parametrize(
    ("operand", "predicate", "value"),
    [
        ("b", core.BinaryPredicate.StringMatchesRegex, "b"),
        ("^(x|y)$", core.BinaryPredicate.StringMatchesRegex, "^(x|y)$"),
        ("b\\ c", core.BinaryPredicate.StringMatchesRegex, "b\\ c"),
        ('b"c"', core.BinaryPredicate.StringMatchesRegex, 'b"c"'),
        ("'b c'", core.BinaryPredicate.StringContainsSubstring, "'b c'"),
        ('"b"c', core.BinaryPredicate.StringContainsSubstring, '"b"c'),
    ],
)
def test_regex_operator_predicate_depends_on_the_first_character(
    operand, predicate, value
):
    assert expr(f"[[ a =~ {operand} ]]") == core.ExtendedTestExpr.BinaryTest(
        predicate, word("a", 3), core.Word(value, None)
    )


def test_logical_structure():
    unary = core.ExtendedTestExpr.UnaryTest
    assert expr("[[ ! -e x || ( -d y ) && -z z ]]") == core.ExtendedTestExpr.Or(
        core.ExtendedTestExpr.Not(unary(core.UnaryPredicate.FileExists, word("x", 8))),
        core.ExtendedTestExpr.And(
            core.ExtendedTestExpr.Parenthesized(
                unary(core.UnaryPredicate.FileExistsAndIsDir, word("y", 18))
            ),
            unary(core.UnaryPredicate.StringHasZeroLength, word("z", 28)),
        ),
    )


@pytest.mark.parametrize(
    ("operator", "node"),
    [("&&", core.ExtendedTestExpr.And), ("||", core.ExtendedTestExpr.Or)],
)
def test_binary_logical_operators_group_to_the_left(operator, node):
    assert expr(f"[[ a {operator} b {operator} c ]]") == node(
        node(non_empty("a", 3), non_empty("b", 8)), non_empty("c", 13)
    )


def test_and_binds_tighter_than_or():
    assert expr("[[ a && b || c ]]") == core.ExtendedTestExpr.Or(
        core.ExtendedTestExpr.And(non_empty("a", 3), non_empty("b", 8)),
        non_empty("c", 13),
    )


def test_not_binds_tighter_than_and():
    assert expr("[[ ! a && b ]]") == core.ExtendedTestExpr.And(
        core.ExtendedTestExpr.Not(non_empty("a", 5)), non_empty("b", 10)
    )
