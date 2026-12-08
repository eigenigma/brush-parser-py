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
    /// `for name [in words]; do ...; done`.
    ///
    /// `values` is `None` when `in` is absent or names no words; upstream does
    /// not tell the two apart.
    ForClauseCommand {
        variable_name: String,
        values: Option<Seq<Py<Word>>>,
        body: Py<DoGroupCommand>,
        loc: Py<SourceSpan>,
    }
}

node_struct! {
    /// `for (( initializer; condition; updater )); do ...; done`.
    ///
    /// The body may also be a brace group. A part left empty parses as an
    /// `UnexpandedArithmeticExpr`, never `None`; its value is `""` unless the
    /// part holds a newline, which it keeps.
    ArithmeticForClauseCommand {
        initializer: Option<Py<UnexpandedArithmeticExpr>>,
        condition: Option<Py<UnexpandedArithmeticExpr>>,
        updater: Option<Py<UnexpandedArithmeticExpr>>,
        body: Py<DoGroupCommand>,
        loc: Py<SourceSpan>,
    }
}

node_struct! {
    /// `case value in cases esac`; `cases` is empty for `case value in esac`.
    CaseClauseCommand { value: Py<Word>, cases: Seq<Py<CaseItem>>, loc: Py<SourceSpan> }
}

node_struct! {
    /// One `[(]patterns) [cmd] post_action` branch of a case clause.
    ///
    /// The last item may omit its terminator and then gets `ExitCase`. `loc`
    /// starts at the optional `(` and ends after the terminator. Without one,
    /// it ends after `)` when `cmd` is `None`, and otherwise where the span of
    /// `cmd` ends, which leaves out trailing redirections; it is `None` when
    /// `cmd` has no span, as for the redirection-only command `>f`.
    CaseItem {
        patterns: Seq<Py<Word>>,
        cmd: Option<Py<CompoundList>>,
        post_action: Py<CaseItemPostAction>,
        loc: Option<Py<SourceSpan>>,
    }
}

unit_enum! {
    /// The terminator of a case item.
    ///
    /// `ExitCase` is `;;`, `UnconditionallyExecuteNextCaseItem` is `;&`, and
    /// `ContinueEvaluatingCases` is `;;&`; `sh_mode=True` rejects the last two.
    upstream::CaseItemPostAction => CaseItemPostAction {
        ExitCase,
        UnconditionallyExecuteNextCaseItem,
        ContinueEvaluatingCases,
    }
}

node_struct! {
    /// `if condition; then list; [elses] fi`.
    ///
    /// The field `then` holds `list`. `elses` is `None` when there is no
    /// `elif` or `else`.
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
    /// `while condition; do ...; done` or `until condition; do ...; done`.
    ///
    /// The enclosing `CompoundCommand.WhileClause` or
    /// `CompoundCommand.UntilClause` tells the two apart.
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

from_rust_struct!(upstream::WhileOrUntilClauseCommand => WhileOrUntilClauseCommand(condition, body, loc));
