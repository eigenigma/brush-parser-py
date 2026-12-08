use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::convert::from_rust_enum;
use crate::node::node_enum;
use crate::seq::Seq;

node_enum! {
    /// A brace expression or the text around one.
    BraceExpressionOrText {
        /// `{...}` with its members.
        ///
        /// Two or more comma-separated `Child` members, or exactly one
        /// sequence member.
        Expr {
            members: Seq<Py<BraceExpressionMember>>
        },
        /// Literal text, verbatim from the source.
        ///
        /// Quotes and backslashes are kept. Some malformed brace expressions,
        /// such as `{a}` or `{a,b`, are text.
        Text {
            text: String
        },
    }
}

node_enum! {
    /// A member of a `BraceExpressionOrText.Expr`.
    BraceExpressionMember {
        /// `{start..end}` or `{start..end..increment}` over integers.
        ///
        /// `end` is inclusive. `increment` is as written (1 when absent; 0 and
        /// negative values kept). `zero_padded_width` is set when either bound
        /// is written with a leading zero, optionally after `-` but not `+`;
        /// it is the length of the longer bound as written, sign included.
        NumberSequence {
            start: i64,
            end: i64,
            increment: i64,
            zero_padded_width: Option<usize>
        },
        /// `{start..end}` or `{start..end..increment}` over single characters.
        ///
        /// `end` is inclusive; `increment` is as in `NumberSequence`.
        CharSequence {
            start: char,
            end: char,
            increment: i64
        },
        /// One comma-separated member, itself text and nested expressions.
        ///
        /// An empty member is a single empty `Text`.
        Child {
            items: Seq<Py<BraceExpressionOrText>>
        },
    }
}

from_rust_enum!(upstream::BraceExpressionOrText => BraceExpressionOrText {
    Expr(members),
    Text(text),
});

from_rust_enum!(upstream::BraceExpressionMember => BraceExpressionMember {
    NumberSequence { start, end, increment, zero_padded_width },
    CharSequence { start, end, increment },
    Child(items),
});
