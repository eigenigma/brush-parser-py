use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::compound::DoGroupCommand;
use crate::ast::lists::CompoundList;
use crate::ast::words::{UnexpandedArithmeticExpr, Word};
use crate::convert::from_rust_struct;
use crate::node::{node_struct, unit_enum};
use crate::seq::Seq;
use crate::source::SourceSpan;

node_struct! {
    /// `for name [in words]; do ...; done`. `values` is `None` when `in` is absent.
    ForClauseCommand {
        variable_name: String,
        values: Option<Seq<Py<Word>>>,
        body: Py<DoGroupCommand>,
        loc: Py<SourceSpan>,
    }
}

node_struct! {
    /// `for (( initializer; condition; updater )); do ...; done`.
    ArithmeticForClauseCommand {
        initializer: Option<Py<UnexpandedArithmeticExpr>>,
        condition: Option<Py<UnexpandedArithmeticExpr>>,
        updater: Option<Py<UnexpandedArithmeticExpr>>,
        body: Py<DoGroupCommand>,
        loc: Py<SourceSpan>,
    }
}

node_struct! {
    /// `case value in cases esac`.
    CaseClauseCommand { value: Py<Word>, cases: Seq<Py<CaseItem>>, loc: Py<SourceSpan> }
}

node_struct! {
    /// One `patterns) cmd ;;` branch of a case clause.
    CaseItem {
        patterns: Seq<Py<Word>>,
        cmd: Option<Py<CompoundList>>,
        post_action: Py<CaseItemPostAction>,
        loc: Option<Py<SourceSpan>>,
    }
}

unit_enum! {
    upstream::CaseItemPostAction => CaseItemPostAction {
        /// `;;`
        ExitCase,
        /// `;&`
        UnconditionallyExecuteNextCaseItem,
        /// `;;&`
        ContinueEvaluatingCases,
    }
}

node_struct! {
    /// `if condition; then ...; [elses] fi`.
    IfClauseCommand {
        condition: Py<CompoundList>,
        then: Py<CompoundList>,
        elses: Option<Seq<Py<ElseClause>>>,
        loc: Py<SourceSpan>,
    }
}

node_struct! {
    /// `elif condition; then body`, or `else body` when `condition` is `None`.
    ElseClause { condition: Option<Py<CompoundList>>, body: Py<CompoundList> }
}

node_struct! {
    WhileOrUntilClauseCommand {
        condition: Py<CompoundList>,
        body: Py<DoGroupCommand>,
        loc: Py<SourceSpan>,
    }
}

from_rust_struct!(upstream::ForClauseCommand => ForClauseCommand { variable_name, values, body, loc });

from_rust_struct!(upstream::ArithmeticForClauseCommand => ArithmeticForClauseCommand { initializer, condition, updater, body, loc });

from_rust_struct!(upstream::CaseClauseCommand => CaseClauseCommand { value, cases, loc });

from_rust_struct!(upstream::CaseItem => CaseItem { patterns, cmd, post_action, loc });

from_rust_struct!(upstream::IfClauseCommand => IfClauseCommand { condition, then, elses, loc });

from_rust_struct!(upstream::ElseClause => ElseClause { condition, body });

from_rust_struct!(upstream::WhileOrUntilClauseCommand => WhileOrUntilClauseCommand, |cx, upstream::WhileOrUntilClauseCommand(condition, body, loc)| { condition: condition, body: body, loc: loc });

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<ForClauseCommand>()?;
    module.add_class::<ArithmeticForClauseCommand>()?;
    module.add_class::<CaseClauseCommand>()?;
    module.add_class::<CaseItem>()?;
    module.add_class::<CaseItemPostAction>()?;
    module.add_class::<IfClauseCommand>()?;
    module.add_class::<ElseClause>()?;
    module.add_class::<WhileOrUntilClauseCommand>()
}
