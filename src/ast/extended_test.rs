use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::words::Word;
use crate::convert::{from_rust_enum, from_rust_struct, from_rust_unit_enum};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::source::SourceSpan;

node_struct! {
    /// `[[ expr ]]`.
    ExtendedTestExprCommand { expr: Py<ExtendedTestExpr>, loc: Py<SourceSpan> }
}

node_enum! {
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
        /// `predicate operand`.
        UnaryTest {
            predicate: Py<UnaryPredicate>,
            operand: Py<Word>
        },
        /// `left predicate right`.
        BinaryTest {
            predicate: Py<BinaryPredicate>,
            left: Py<Word>,
            right: Py<Word>
        },
    }
}

unit_enum! {
    UnaryPredicate {
        /// `-e`
        FileExists,
        /// `-b`
        FileExistsAndIsBlockSpecialFile,
        /// `-c`
        FileExistsAndIsCharSpecialFile,
        /// `-d`
        FileExistsAndIsDir,
        /// `-f`
        FileExistsAndIsRegularFile,
        /// `-g`
        FileExistsAndIsSetgid,
        /// `-h`
        FileExistsAndIsSymlink,
        /// `-k`
        FileExistsAndHasStickyBit,
        /// `-p`
        FileExistsAndIsFifo,
        /// `-r`
        FileExistsAndIsReadable,
        /// `-s`
        FileExistsAndIsNotZeroLength,
        /// `-t`
        FdIsOpenTerminal,
        /// `-u`
        FileExistsAndIsSetuid,
        /// `-w`
        FileExistsAndIsWritable,
        /// `-x`
        FileExistsAndIsExecutable,
        /// `-G`
        FileExistsAndOwnedByEffectiveGroupId,
        /// `-N`
        FileExistsAndModifiedSinceLastRead,
        /// `-O`
        FileExistsAndOwnedByEffectiveUserId,
        /// `-S`
        FileExistsAndIsSocket,
        /// `-o`
        ShellOptionEnabled,
        /// `-v`
        ShellVariableIsSetAndAssigned,
        /// `-R`
        ShellVariableIsSetAndNameRef,
        /// `-z`
        StringHasZeroLength,
        /// `-n`
        StringHasNonZeroLength,
    }
}

unit_enum! {
    BinaryPredicate {
        /// `-ef`
        FilesReferToSameDeviceAndInodeNumbers,
        /// `-nt`
        LeftFileIsNewerOrExistsWhenRightDoesNot,
        /// `-ot`
        LeftFileIsOlderOrDoesNotExistWhenRightDoes,
        /// `==` against a pattern
        StringExactlyMatchesPattern,
        /// `!=` against a pattern
        StringDoesNotExactlyMatchPattern,
        /// `=~`
        StringMatchesRegex,
        /// `==` against a string
        StringExactlyMatchesString,
        /// `!=` against a string
        StringDoesNotExactlyMatchString,
        /// `=~` used as substring containment
        StringContainsSubstring,
        /// `<`
        LeftSortsBeforeRight,
        /// `>`
        LeftSortsAfterRight,
        /// `-eq`
        ArithmeticEqualTo,
        /// `-ne`
        ArithmeticNotEqualTo,
        /// `-lt`
        ArithmeticLessThan,
        /// `-le`
        ArithmeticLessThanOrEqualTo,
        /// `-gt`
        ArithmeticGreaterThan,
        /// `-ge`
        ArithmeticGreaterThanOrEqualTo,
    }
}

from_rust_struct!(upstream::ExtendedTestExprCommand => ExtendedTestExprCommand, value {
    expr: value.expr,
    loc: value.loc,
});

from_rust_enum!(upstream::ExtendedTestExpr => ExtendedTestExpr {
    And(left, right),
    Or(left, right),
    Not(expr),
    Parenthesized(expr),
    UnaryTest(predicate, operand),
    BinaryTest(predicate, left, right),
});

from_rust_unit_enum!(upstream::UnaryPredicate => UnaryPredicate {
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
});

from_rust_unit_enum!(upstream::BinaryPredicate => BinaryPredicate {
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
});

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<ExtendedTestExprCommand>()?;
    module.add_class::<ExtendedTestExpr>()?;
    module.add_class::<UnaryPredicate>()?;
    module.add_class::<BinaryPredicate>()
}
