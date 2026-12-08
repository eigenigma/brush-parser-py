use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::ast::words::UnexpandedArithmeticExpr;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct};
use crate::seq::Seq;
use crate::word::expressions::ParameterExpr;

node_struct! {
    /// A `WordPiece` and its span in the parsed string.
    ///
    /// `start` and `end` are char offsets into the string given to
    /// `parse_word` or `parse_heredoc` (for a `Word`, its `value`), nested
    /// pieces included; `end` is exclusive.
    WordPieceWithSource { piece: Py<WordPiece>, start: usize, end: usize }
}

node_enum! {
    /// A piece of a word, as `parse_word` and `parse_heredoc` split it.
    WordPiece {
        /// Literal text, verbatim from the source.
        ///
        /// Inside double quotes or a heredoc it keeps quote and backslash
        /// characters; a `$` that starts no expansion is text too.
        Text {
            text: String
        },
        /// `'...'`, quotes excluded.
        SingleQuotedText {
            text: String
        },
        /// `$'...'`, quotes excluded, escapes left undecoded.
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
        /// A tilde prefix such as `~` or `~user`.
        TildeExpansion {
            expr: Py<TildeExpr>
        },
        /// `$x` or `${...}`.
        ParameterExpansion {
            expr: Py<ParameterExpr>
        },
        /// `$(...)`, holding the command text unparsed.
        CommandSubstitution {
            command: String
        },
        /// `` `...` ``, holding the command text unparsed.
        ///
        /// A backslash before a dollar sign, a backquote or another
        /// backslash is removed; then, if `command` ends in an odd number of
        /// backslashes, one more is appended. `command` is not a source slice.
        BackquotedCommandSubstitution {
            command: String
        },
        /// A backslash and the character it escapes, backslash included.
        EscapeSequence {
            text: String
        },
        /// `$((...))` or the legacy `$[...]`.
        ArithmeticExpression {
            expr: Py<UnexpandedArithmeticExpr>
        },
    }
}

node_enum! {
    /// The tilde prefix a `TildeExpansion` holds.
    TildeExpr {
        /// `~`.
        Home {},
        /// `~user`; also `~N` when N does not fit `n`.
        UserHome {
            user: String
        },
        /// `~+`.
        WorkingDir {},
        /// `~-`.
        OldWorkingDir {},
        /// `~+N` or `~N`, `plus_used` true for `~+N`.
        ///
        /// `n` counts from 0 at the top of the directory stack.
        NthDirFromTopOfDirStack {
            n: usize,
            plus_used: bool
        },
        /// `~-N`, `n` counting from 0 at the bottom of the directory stack.
        NthDirFromBottomOfDirStack {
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
