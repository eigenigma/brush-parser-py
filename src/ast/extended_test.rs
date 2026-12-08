use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::words::Word;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::source::SourceSpan;

node_struct! {
    /// `[[ expr ]]`.
    ExtendedTestExprCommand { expr: Py<ExtendedTestExpr>, loc: Py<SourceSpan> }
}

node_enum! {
    /// An expression inside `[[ ]]`.
    ///
    /// `!` binds tighter than `&&`, and `&&` tighter than `||`; `&&` and `||`
    /// group to the left.
    ExtendedTestExpr {
        /// `left && right`.
        And {
            left: Py<ExtendedTestExpr>,
            right: Py<ExtendedTestExpr>
        },
        /// `left || right`.
        Or {
            left: Py<ExtendedTestExpr>,
            right: Py<ExtendedTestExpr>
        },
        /// `! expr`.
        Not {
            expr: Py<ExtendedTestExpr>
        },
        /// `( expr )`.
        Parenthesized {
            expr: Py<ExtendedTestExpr>
        },
        /// `predicate operand`, or a bare `operand` with `StringHasNonZeroLength`.
        UnaryTest {
            predicate: Py<UnaryPredicate>,
            operand: Py<Word>
        },
        /// `left predicate right`.
        ///
        /// For `=~`, `right` has no location, and whitespace between its
        /// tokens collapses to one space: `(x  y)|z` becomes `(x y)|z`.
        BinaryTest {
            predicate: Py<BinaryPredicate>,
            left: Py<Word>,
            right: Py<Word>
        },
    }
}

unit_enum! {
    /// A unary operator inside `[[ ]]`.
    ///
    /// `FileExists` is `-e` or `-a`, `FileExistsAndIsBlockSpecialFile` is
    /// `-b`, `FileExistsAndIsCharSpecialFile` is `-c`, `FileExistsAndIsDir` is
    /// `-d`, `FileExistsAndIsRegularFile` is `-f`, `FileExistsAndIsSetgid` is
    /// `-g`, `FileExistsAndIsSymlink` is `-h` or `-L`,
    /// `FileExistsAndHasStickyBit` is `-k`, `FileExistsAndIsFifo` is `-p`,
    /// `FileExistsAndIsReadable` is `-r`, `FileExistsAndIsNotZeroLength` is
    /// `-s`, `FdIsOpenTerminal` is `-t`, `FileExistsAndIsSetuid` is `-u`,
    /// `FileExistsAndIsWritable` is `-w`, `FileExistsAndIsExecutable` is `-x`,
    /// `FileExistsAndOwnedByEffectiveGroupId` is `-G`,
    /// `FileExistsAndModifiedSinceLastRead` is `-N`,
    /// `FileExistsAndOwnedByEffectiveUserId` is `-O`, `FileExistsAndIsSocket`
    /// is `-S`, `ShellOptionEnabled` is `-o`, `ShellVariableIsSetAndAssigned`
    /// is `-v`, `ShellVariableIsSetAndNameRef` is `-R`, `StringHasZeroLength`
    /// is `-z`, and `StringHasNonZeroLength` is `-n`.
    upstream::UnaryPredicate => UnaryPredicate {
        FileExists,
        FileExistsAndIsBlockSpecialFile,
        FileExistsAndIsCharSpecialFile,
        FileExistsAndIsDir,
        FileExistsAndIsRegularFile,
        FileExistsAndIsSetgid,
        FileExistsAndIsSymlink,
        FileExistsAndHasStickyBit,
        FileExistsAndIsFifo,
        FileExistsAndIsReadable,
        FileExistsAndIsNotZeroLength,
        FdIsOpenTerminal,
        FileExistsAndIsSetuid,
        FileExistsAndIsWritable,
        FileExistsAndIsExecutable,
        FileExistsAndOwnedByEffectiveGroupId,
        FileExistsAndModifiedSinceLastRead,
        FileExistsAndOwnedByEffectiveUserId,
        FileExistsAndIsSocket,
        ShellOptionEnabled,
        ShellVariableIsSetAndAssigned,
        ShellVariableIsSetAndNameRef,
        StringHasZeroLength,
        StringHasNonZeroLength,
    }
}

unit_enum! {
    /// A binary operator inside `[[ ]]`.
    ///
    /// `FilesReferToSameDeviceAndInodeNumbers` is `-ef`,
    /// `LeftFileIsNewerOrExistsWhenRightDoesNot` is `-nt`,
    /// `LeftFileIsOlderOrDoesNotExistWhenRightDoes` is `-ot`,
    /// `StringExactlyMatchesPattern` is `==` or `=`,
    /// `StringDoesNotExactlyMatchPattern` is `!=`, `StringMatchesRegex` is
    /// `=~`, `StringContainsSubstring` is `=~` with a right operand that
    /// starts with `'` or `"`, `LeftSortsBeforeRight` is `<`,
    /// `LeftSortsAfterRight` is `>`, `ArithmeticEqualTo` is `-eq`,
    /// `ArithmeticNotEqualTo` is `-ne`, `ArithmeticLessThan` is `-lt`,
    /// `ArithmeticLessThanOrEqualTo` is `-le`, `ArithmeticGreaterThan` is
    /// `-gt`, and `ArithmeticGreaterThanOrEqualTo` is `-ge`.
    ///
    /// `StringExactlyMatchesString` (`=` or `==`) and
    /// `StringDoesNotExactlyMatchString` (`!=`) mirror upstream's parser for
    /// the `test` builtin. No entry point here produces them: `test a = b`
    /// parses as a simple command.
    upstream::BinaryPredicate => BinaryPredicate {
        FilesReferToSameDeviceAndInodeNumbers,
        LeftFileIsNewerOrExistsWhenRightDoesNot,
        LeftFileIsOlderOrDoesNotExistWhenRightDoes,
        StringExactlyMatchesPattern,
        StringDoesNotExactlyMatchPattern,
        StringMatchesRegex,
        StringExactlyMatchesString,
        StringDoesNotExactlyMatchString,
        StringContainsSubstring,
        LeftSortsBeforeRight,
        LeftSortsAfterRight,
        ArithmeticEqualTo,
        ArithmeticNotEqualTo,
        ArithmeticLessThan,
        ArithmeticLessThanOrEqualTo,
        ArithmeticGreaterThan,
        ArithmeticGreaterThanOrEqualTo,
    }
}

from_rust_struct!(upstream::ExtendedTestExprCommand => ExtendedTestExprCommand { expr, loc });

from_rust_enum!(upstream::ExtendedTestExpr => ExtendedTestExpr {
    And(left, right),
    Or(left, right),
    Not(expr),
    Parenthesized(expr),
    UnaryTest(predicate, operand),
    BinaryTest(predicate, left, right),
});
