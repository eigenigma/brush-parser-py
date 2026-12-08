use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::convert::from_rust_enum;
use crate::node::node_enum;
use crate::seq::Seq;

node_enum! {
    BraceExpressionOrText {
        /// `{...}`, holding the comma-separated members.
        Expr {
            members: Seq<Py<BraceExpressionMember>>
        },
        Text {
            text: String
        },
    }
}

node_enum! {
    BraceExpressionMember {
        /// `{start..end..increment}` over integers, `end` inclusive.
        NumberSequence {
            start: i64,
            end: i64,
            increment: i64,
            /// Width each member is zero-padded to; set when either bound is
            /// written with a leading zero.
            zero_padded_width: Option<usize>
        },
        /// `{start..end..increment}` over single characters, `end` inclusive.
        CharSequence {
            start: char,
            end: char,
            increment: i64
        },
        /// One comma-separated member, itself text and nested expressions.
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

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<BraceExpressionOrText>()?;
    module.add_class::<BraceExpressionMember>()
}
