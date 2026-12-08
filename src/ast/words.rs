use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::convert::from_rust_struct;
use crate::node::node_struct;
use crate::source::SourceSpan;

node_struct! {
    /// An unexpanded word.
    ///
    /// `value` is normalised text: a line continuation is removed, a `<<-`
    /// here-document body loses its leading tabs, and the word of an array
    /// assignment is rebuilt from its elements. Word-piece offsets index
    /// `value`. `loc` indexes the original program; it is `None` for
    /// assignment values, array elements and the right operand of `=~`.
    Word { value: String, loc: Option<Py<SourceSpan>> }
}

node_struct! {
    /// Arithmetic text, neither expanded nor parsed; it has no location.
    ///
    /// In a `(( ))` command and the clauses of an arithmetic `for`, the text
    /// is rejoined from the tokenizer's tokens: runs of spaces and tabs
    /// between tokens collapse to one space and are dropped at both ends, and
    /// a line continuation is removed, also inside double quotes but not
    /// inside single quotes; the rest of a token, such as a quoted string or
    /// a command substitution, is kept.
    /// Inside a word, as in `$(( ))` or `${x:offset:length}`, the text is
    /// taken verbatim from the word. The text may be empty, as in
    /// `for ((;;))`.
    UnexpandedArithmeticExpr { value: String }
}

from_rust_struct!(upstream::Word => Word { value, loc });

from_rust_struct!(upstream::UnexpandedArithmeticExpr => UnexpandedArithmeticExpr { value });
