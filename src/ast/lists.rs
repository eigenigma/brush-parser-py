use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::commands::Command;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::seq::Seq;
use crate::source::SourceSpan;

node_struct! {
    Program { complete_commands: Seq<Py<CompoundList>> }
}

node_struct! {
    CompoundList { items: Seq<Py<CompoundListItem>> }
}

node_struct! {
    CompoundListItem { list: Py<AndOrList>, separator: Py<SeparatorOperator> }
}

unit_enum! {
    upstream::SeparatorOperator => SeparatorOperator {
        /// `&`
        Async,
        /// `;` or a newline
        Sequence,
    }
}

node_struct! {
    AndOrList { first: Py<Pipeline>, additional: Seq<Py<AndOr>> }
}

node_enum! {
    /// An operator and the pipeline that follows it.
    AndOr {
        /// `&&`.
        And {
            pipeline: Py<Pipeline>
        },
        /// `||`.
        Or {
            pipeline: Py<Pipeline>
        },
    }
}

node_enum! {
    PipelineTimed {
        /// `time`.
        Timed {
            loc: Py<SourceSpan>
        },
        /// `time -p`.
        TimedWithPosixOutput {
            loc: Py<SourceSpan>
        },
    }
}

node_struct! {
    /// `bang` is true for a leading `!`, which negates the exit status.
    Pipeline { timed: Option<Py<PipelineTimed>>, bang: bool, seq: Seq<Py<Command>> }
}

from_rust_struct!(upstream::Program => Program { complete_commands });

from_rust_struct!(upstream::CompoundList => CompoundList, |cx, upstream::CompoundList(items)| { items: items });

from_rust_struct!(upstream::CompoundListItem => CompoundListItem, |cx, upstream::CompoundListItem(list, separator)| { list: list, separator: separator });

from_rust_struct!(upstream::AndOrList => AndOrList { first, additional });

from_rust_enum!(upstream::AndOr => AndOr {
    And(pipeline),
    Or(pipeline),
});

from_rust_enum!(upstream::PipelineTimed => PipelineTimed {
    Timed(loc),
    TimedWithPosixOutput(loc),
});

from_rust_struct!(upstream::Pipeline => Pipeline { timed, bang, seq });

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<Program>()?;
    module.add_class::<CompoundList>()?;
    module.add_class::<CompoundListItem>()?;
    module.add_class::<SeparatorOperator>()?;
    module.add_class::<AndOrList>()?;
    module.add_class::<AndOr>()?;
    module.add_class::<PipelineTimed>()?;
    module.add_class::<Pipeline>()
}
