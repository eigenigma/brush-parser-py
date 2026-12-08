use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::clauses::{
    ArithmeticForClauseCommand, CaseClauseCommand, ForClauseCommand, IfClauseCommand,
    WhileOrUntilClauseCommand,
};
use crate::ast::commands::Command;
use crate::ast::extended_test::ExtendedTestExprCommand;
use crate::ast::lists::CompoundList;
use crate::ast::redirects::RedirectList;
use crate::ast::words::{UnexpandedArithmeticExpr, Word};
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct};
use crate::source::SourceSpan;

node_enum! {
    /// A compound command; each variant holds its payload in `command`.
    ///
    /// Redirections after it belong to the enclosing `Command.Compound` or
    /// `FunctionBody`.
    CompoundCommand {
        /// An arithmetic command; see `ArithmeticCommand`.
        Arithmetic {
            command: Py<ArithmeticCommand>
        },
        /// An arithmetic `for` loop; see `ArithmeticForClauseCommand`.
        ArithmeticForClause {
            command: Py<ArithmeticForClauseCommand>
        },
        /// A brace group; see `BraceGroupCommand`.
        BraceGroup {
            command: Py<BraceGroupCommand>
        },
        /// A subshell; see `SubshellCommand`.
        Subshell {
            command: Py<SubshellCommand>
        },
        /// A `for` loop over words; see `ForClauseCommand`.
        ForClause {
            command: Py<ForClauseCommand>
        },
        /// A `case` statement; see `CaseClauseCommand`.
        CaseClause {
            command: Py<CaseClauseCommand>
        },
        /// An `if` statement; see `IfClauseCommand`.
        IfClause {
            command: Py<IfClauseCommand>
        },
        /// A `while` loop; see `WhileOrUntilClauseCommand`.
        WhileClause {
            command: Py<WhileOrUntilClauseCommand>
        },
        /// An `until` loop; see `WhileOrUntilClauseCommand`.
        UntilClause {
            command: Py<WhileOrUntilClauseCommand>
        },
        /// A coprocess; see `CoprocessCommand`.
        Coprocess {
            command: Py<CoprocessCommand>
        },
        /// An extended test; see `ExtendedTestExprCommand`.
        ExtendedTest {
            command: Py<ExtendedTestExprCommand>
        },
    }
}

node_struct! {
    /// `(( expr ))`.
    ///
    /// `((a) )`, whose closing parentheses are apart, is a subshell inside a
    /// subshell instead.
    ArithmeticCommand { expr: Py<UnexpandedArithmeticExpr>, loc: Py<SourceSpan> }
}

node_struct! {
    /// `( list )`.
    ///
    /// Also the body of a process substitution, where `loc` covers `(list)`.
    SubshellCommand { list: Py<CompoundList>, loc: Py<SourceSpan> }
}

node_struct! {
    /// `{ list; }`.
    BraceGroupCommand { list: Py<CompoundList>, loc: Py<SourceSpan> }
}

node_struct! {
    /// `do list; done`, or `{ list; }` as the body of an arithmetic `for` loop.
    ///
    /// `loc` covers the delimiters.
    DoGroupCommand { list: Py<CompoundList>, loc: Py<SourceSpan> }
}

node_struct! {
    /// `coproc [name] command`.
    ///
    /// `name` is set only when a compound command follows it: `coproc n a`
    /// runs the simple command `n a`. Redirections after the body belong to
    /// `body`, and `loc` stops before them.
    CoprocessCommand { name: Option<Py<Word>>, body: Py<Command>, loc: Py<SourceSpan> }
}

node_struct! {
    /// `fname() body` or `function fname [()] body`.
    ///
    /// `fname.loc` covers the name only, never the `function` keyword.
    FunctionDefinition { fname: Py<Word>, body: Py<FunctionBody> }
}

node_struct! {
    /// A function's compound command and the redirections that follow it.
    ///
    /// `redirects` is `None` when no redirection follows; `|&` after the
    /// function adds its `2>&1` here.
    FunctionBody { command: Py<CompoundCommand>, redirects: Option<Py<RedirectList>> }
}

from_rust_enum!(upstream::CompoundCommand => CompoundCommand {
    Arithmetic(command),
    ArithmeticForClause(command),
    BraceGroup(command),
    Subshell(command),
    ForClause(command),
    CaseClause(command),
    IfClause(command),
    WhileClause(command),
    UntilClause(command),
    Coprocess(command),
    ExtendedTest(command),
});

from_rust_struct!(upstream::ArithmeticCommand => ArithmeticCommand { expr, loc });

from_rust_struct!(upstream::SubshellCommand => SubshellCommand { list, loc });

from_rust_struct!(upstream::BraceGroupCommand => BraceGroupCommand { list, loc });

from_rust_struct!(upstream::DoGroupCommand => DoGroupCommand { list, loc });

from_rust_struct!(upstream::CoprocessCommand => CoprocessCommand { name, body, loc });

from_rust_struct!(upstream::FunctionDefinition => FunctionDefinition { fname, body });

from_rust_struct!(upstream::FunctionBody => FunctionBody(command, redirects));
