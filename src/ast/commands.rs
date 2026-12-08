use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::compound::{CompoundCommand, FunctionDefinition, SubshellCommand};
use crate::ast::redirects::{IoRedirect, RedirectList};
use crate::ast::words::Word;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::seq::Seq;
use crate::source::SourceSpan;

node_enum! {
    Command {
        /// An external program, builtin, function or similar.
        Simple {
            command: Py<SimpleCommand>
        },
        Compound {
            command: Py<CompoundCommand>,
            redirects: Option<Py<RedirectList>>
        },
        Function {
            definition: Py<FunctionDefinition>
        },
    }
}

node_struct! {
    SimpleCommand {
        prefix: Option<Py<CommandPrefix>>,
        word_or_name: Option<Py<Word>>,
        suffix: Option<Py<CommandSuffix>>,
    }
}

node_struct! {
    /// Items before the command name: assignments and redirections.
    CommandPrefix { items: Seq<Py<CommandPrefixOrSuffixItem>> }
}

node_struct! {
    /// Items after the command name: arguments, declarations and redirections.
    CommandSuffix { items: Seq<Py<CommandPrefixOrSuffixItem>> }
}

unit_enum! {
    upstream::ProcessSubstitutionKind => ProcessSubstitutionKind {
        /// `<(...)`
        Read,
        /// `>(...)`
        Write,
    }
}

node_enum! {
    CommandPrefixOrSuffixItem {
        IoRedirect {
            redirect: Py<IoRedirect>
        },
        Word {
            word: Py<Word>
        },
        /// An assignment paired with the source word it parses from.
        AssignmentWord {
            assignment: Py<Assignment>,
            word: Py<Word>
        },
        ProcessSubstitution {
            kind: Py<ProcessSubstitutionKind>,
            command: Py<SubshellCommand>
        },
    }
}

node_struct! {
    Assignment {
        name: Py<AssignmentName>,
        value: Py<AssignmentValue>,
        append: bool,
        loc: Py<SourceSpan>,
    }
}

node_enum! {
    AssignmentName {
        VariableName {
            name: String
        },
        /// `index` is the unexpanded index expression.
        ArrayElementName {
            name: String,
            index: String
        },
    }
}

node_enum! {
    AssignmentValue {
        Scalar {
            word: Py<Word>
        },
        /// `elements` holds `(key, word)` pairs.
        ///
        /// `key` is `None` for positional elements.
        Array {
            elements: Seq<(Option<Py<Word>>, Py<Word>)>
        },
    }
}

from_rust_enum!(upstream::Command => Command {
    Simple(command),
    Compound(command, redirects),
    Function(definition),
});

from_rust_struct!(upstream::SimpleCommand => SimpleCommand { prefix, word_or_name, suffix });

from_rust_struct!(upstream::CommandPrefix => CommandPrefix, |cx, upstream::CommandPrefix(items)| { items: items });

from_rust_struct!(upstream::CommandSuffix => CommandSuffix, |cx, upstream::CommandSuffix(items)| { items: items });

from_rust_enum!(upstream::CommandPrefixOrSuffixItem => CommandPrefixOrSuffixItem {
    IoRedirect(redirect),
    Word(word),
    AssignmentWord(assignment, word),
    ProcessSubstitution(kind, command),
});

from_rust_struct!(upstream::Assignment => Assignment { name, value, append, loc });

from_rust_enum!(upstream::AssignmentName => AssignmentName {
    VariableName(name),
    ArrayElementName(name, index),
});

from_rust_enum!(upstream::AssignmentValue => AssignmentValue {
    Scalar(word),
    Array(elements),
});

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<Command>()?;
    module.add_class::<SimpleCommand>()?;
    module.add_class::<CommandPrefix>()?;
    module.add_class::<CommandSuffix>()?;
    module.add_class::<ProcessSubstitutionKind>()?;
    module.add_class::<CommandPrefixOrSuffixItem>()?;
    module.add_class::<Assignment>()?;
    module.add_class::<AssignmentName>()?;
    module.add_class::<AssignmentValue>()
}
