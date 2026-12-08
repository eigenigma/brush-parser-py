use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::ast::words::UnexpandedArithmeticExpr;
use crate::convert::{Conversion, FromRust, enum_node, from_rust_struct};
use crate::node::{node_enum, node_struct};
use crate::seq::Seq;
use crate::word::expressions::ParameterExpr;

node_struct! {
    /// Char offsets into the whole string handed to the word parser.
    ///
    /// `start` and `end` are for nested pieces too; `end` exclusive.
    WordPieceWithSource { piece: Py<WordPiece>, start: usize, end: usize }
}

node_enum! {
    WordPiece {
        /// Unquoted and unescaped.
        Text {
            text: String
        },
        /// `'...'`, quotes excluded.
        SingleQuotedText {
            text: String
        },
        /// `$'...'`, quotes excluded.
        AnsiCQuotedText {
            text: String
        },
        /// `"..."`, quotes excluded.
        DoubleQuotedSequence {
            pieces: Seq<WordPieceWithSource>
        },
        /// `$"..."`, quotes excluded.
        GettextDoubleQuotedSequence {
            pieces: Seq<WordPieceWithSource>
        },
        TildeExpansion {
            expr: Py<TildeExpr>
        },
        ParameterExpansion {
            expr: Py<ParameterExpr>
        },
        /// `$(...)`, holding the command text unparsed.
        CommandSubstitution {
            command: String
        },
        /// `` `...` ``, holding the command text unparsed.
        BackquotedCommandSubstitution {
            command: String
        },
        EscapeSequence {
            text: String
        },
        /// `$((...))`.
        ArithmeticExpression {
            expr: Py<UnexpandedArithmeticExpr>
        },
    }
}

node_enum! {
    TildeExpr {
        /// `~`.
        Home {},
        /// `~user`.
        UserHome {
            user: String
        },
        /// `~+`.
        WorkingDir {},
        /// `~-`.
        OldWorkingDir {},
        /// `~+N` or `~N`.
        NthDirFromTopOfDirStack {
            /// 0-based from the top of the directory stack.
            n: usize,
            plus_used: bool
        },
        /// `~-N`.
        NthDirFromBottomOfDirStack {
            /// 0-based from the bottom of the directory stack.
            n: usize
        },
    }
}

from_rust_struct!(upstream::WordPieceWithSource => WordPieceWithSource, |cx, value| {
    piece: value.piece,
    start: cx.char_index(value.start_index)?,
    end: cx.char_index(value.end_index)?,
});

impl FromRust<upstream::WordPiece> for Py<WordPiece> {
    fn from_rust(cx: &Conversion<'_, '_>, value: &upstream::WordPiece) -> PyResult<Self> {
        let node = match value {
            upstream::WordPiece::Text(text) => WordPiece::Text { text: text.clone() },
            upstream::WordPiece::SingleQuotedText(text) => {
                WordPiece::SingleQuotedText { text: text.clone() }
            }
            upstream::WordPiece::AnsiCQuotedText(text) => {
                WordPiece::AnsiCQuotedText { text: text.clone() }
            }
            upstream::WordPiece::DoubleQuotedSequence(pieces) => WordPiece::DoubleQuotedSequence {
                pieces: FromRust::from_rust(cx, pieces)?,
            },
            upstream::WordPiece::GettextDoubleQuotedSequence(pieces) => {
                WordPiece::GettextDoubleQuotedSequence {
                    pieces: FromRust::from_rust(cx, pieces)?,
                }
            }
            upstream::WordPiece::TildeExpansion(expr) => WordPiece::TildeExpansion {
                expr: FromRust::from_rust(cx, expr)?,
            },
            upstream::WordPiece::ParameterExpansion(expr) => WordPiece::ParameterExpansion {
                expr: FromRust::from_rust(cx, expr)?,
            },
            upstream::WordPiece::CommandSubstitution(command) => WordPiece::CommandSubstitution {
                command: command.clone(),
            },
            upstream::WordPiece::BackquotedCommandSubstitution(command) => {
                WordPiece::BackquotedCommandSubstitution {
                    command: command.clone(),
                }
            }
            upstream::WordPiece::EscapeSequence(text) => {
                WordPiece::EscapeSequence { text: text.clone() }
            }
            upstream::WordPiece::ArithmeticExpression(expr) => WordPiece::ArithmeticExpression {
                expr: FromRust::from_rust(cx, expr)?,
            },
        };
        enum_node(cx.py(), node)
    }
}

impl FromRust<upstream::TildeExpr> for Py<TildeExpr> {
    fn from_rust(cx: &Conversion<'_, '_>, value: &upstream::TildeExpr) -> PyResult<Self> {
        let node = match value {
            upstream::TildeExpr::Home => TildeExpr::Home {},
            upstream::TildeExpr::UserHome(user) => TildeExpr::UserHome { user: user.clone() },
            upstream::TildeExpr::WorkingDir => TildeExpr::WorkingDir {},
            upstream::TildeExpr::OldWorkingDir => TildeExpr::OldWorkingDir {},
            upstream::TildeExpr::NthDirFromTopOfDirStack { n, plus_used } => {
                TildeExpr::NthDirFromTopOfDirStack {
                    n: *n,
                    plus_used: *plus_used,
                }
            }
            upstream::TildeExpr::NthDirFromBottomOfDirStack { n } => {
                TildeExpr::NthDirFromBottomOfDirStack { n: *n }
            }
        };
        enum_node(cx.py(), node)
    }
}

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<WordPieceWithSource>()?;
    module.add_class::<WordPiece>()?;
    module.add_class::<TildeExpr>()
}
