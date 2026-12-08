use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::commands::Command;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::seq::Seq;
use crate::source::SourceSpan;

node_struct! {
    /// A parsed program: one `CompoundList` per complete command.
    ///
    /// A complete command ends at a newline outside any construct; a trailing
    /// operator such as `&&` or `|` continues it onto the next line.
    /// `complete_commands` is empty for an empty or comment-only program.
    Program { complete_commands: Seq<Py<CompoundList>> }
}

node_struct! {
    /// A sequence of and-or lists, each ended by a separator.
    ///
    /// Holds a complete command of a `Program` and the body of a compound
    /// command.
    CompoundList { items: Seq<Py<CompoundListItem>> }
}

node_struct! {
    /// An and-or list and the separator that ends it.
    CompoundListItem { list: Py<AndOrList>, separator: Py<SeparatorOperator> }
}

unit_enum! {
    /// The separator that ends an item of a `CompoundList`.
    ///
    /// `Async` is `&`; `Sequence` is `;`, a newline, or no operator at all
    /// before the end of the list.
    upstream::SeparatorOperator => SeparatorOperator {
        Async,
        Sequence,
    }
}

node_struct! {
    /// A pipeline followed by pipelines joined with `&&` or `||`.
    ///
    /// `additional` is empty when there is no operator.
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
    /// The `time` keyword before a pipeline.
    ///
    /// `loc` covers the keyword and its `-p` option, not the pipeline. With
    /// `sh_mode=True`, `time` is an ordinary command name instead.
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
    /// Commands joined with `|`, each one's output fed to the next one's input.
    ///
    /// `bang` is true for an odd number of leading `!`, each of which negates
    /// the exit status. `seq` is empty when no command follows the leading
    /// `!` or, unless `sh_mode=True`, `time`. `! time a` is not timed: it
    /// runs a command named `time`. `|&` also pipes standard error: the
    /// command before it gets an unlocated `2>&1` after its own redirections,
    /// in its suffix, its compound-command `redirects` or its function body's
    /// `redirects`.
    Pipeline { timed: Option<Py<PipelineTimed>>, bang: bool, seq: Seq<Py<Command>> }
}

from_rust_struct!(upstream::Program => Program { complete_commands });

from_rust_struct!(upstream::CompoundList => CompoundList(items));

from_rust_struct!(upstream::CompoundListItem => CompoundListItem(list, separator));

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
