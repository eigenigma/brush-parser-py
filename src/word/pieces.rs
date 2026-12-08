use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::ast::words::UnexpandedArithmeticExpr;
use crate::convert::{from_rust_enum, from_rust_struct};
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
            pieces: Seq<Py<WordPieceWithSource>>
        },
        /// `$"..."`, quotes excluded.
        GettextDoubleQuotedSequence {
            pieces: Seq<Py<WordPieceWithSource>>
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

from_rust_struct!(upstream::WordPieceWithSource => WordPieceWithSource, |cx, upstream::WordPieceWithSource { piece, start_index, end_index }| {
    piece: piece,
    start: &cx.char_index(*start_index)?,
    end: &cx.char_index(*end_index)?,
});

from_rust_enum!(upstream::WordPiece => WordPiece {
    Text(text),
    SingleQuotedText(text),
    AnsiCQuotedText(text),
    DoubleQuotedSequence(pieces),
    GettextDoubleQuotedSequence(pieces),
    TildeExpansion(expr),
    ParameterExpansion(expr),
    CommandSubstitution(command),
    BackquotedCommandSubstitution(command),
    EscapeSequence(text),
    ArithmeticExpression(expr),
});

from_rust_enum!(upstream::TildeExpr => TildeExpr {
    Home,
    UserHome(user),
    WorkingDir,
    OldWorkingDir,
    NthDirFromTopOfDirStack { n, plus_used },
    NthDirFromBottomOfDirStack { n },
});

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<WordPieceWithSource>()?;
    module.add_class::<WordPiece>()?;
    module.add_class::<TildeExpr>()
}
