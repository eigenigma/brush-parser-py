use pyo3::prelude::*;

use crate::convert::from_rust_struct;
use crate::node::node_struct;

node_struct! {
    /// A position in the `str` handed to `parse_program`.
    ///
    /// `index` is the 0-based char index, converted from the byte offset
    /// upstream reports. `line` and `column` are 1-based; `column` counts
    /// chars within the line.
    SourcePosition { index: usize, line: usize, column: usize }
}

node_struct! {
    /// A range of the `str` handed to `parse_program`; `end` is exclusive.
    ///
    /// While a here document is pending, upstream starts a word's span one
    /// char early: in `cat <<EOF b`, the span of `b` also covers the blank
    /// before it.
    SourceSpan { start: Py<SourcePosition>, end: Py<SourcePosition> }
}

from_rust_struct!(brush_parser::SourcePosition => SourcePosition, |cx, brush_parser::SourcePosition { byte_offset, line, column }| {
    index: &cx.char_index(*byte_offset)?,
    line: line,
    column: column,
});

from_rust_struct!(brush_parser::SourceSpan => SourceSpan { start, end });
