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
    /// One command of a pipeline.
    Command {
        /// A command name with its arguments, or assignments and redirections alone.
        Simple {
            command: Py<SimpleCommand>
        },
        /// A compound command and the redirections that follow it.
        ///
        /// `redirects` is `None` when there are none; a following `|&` adds
        /// an unlocated `2>&1`.
        Compound {
            command: Py<CompoundCommand>,
            redirects: Option<Py<RedirectList>>
        },
        /// A function definition.
        Function {
            definition: Py<FunctionDefinition>
        },
    }
}

node_struct! {
    /// Prefix items, a command name and suffix items.
    ///
    /// `word_or_name` is `None` for a command made only of assignments and
    /// redirections; `prefix` and `suffix` are `None` when empty.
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
    /// Items after the command name.
    ///
    /// Words, assignment words, redirections and process substitutions. A
    /// command with no name has a suffix only for the `2>&1` that `|&` adds.
    CommandSuffix { items: Seq<Py<CommandPrefixOrSuffixItem>> }
}

unit_enum! {
    /// The direction of a process substitution.
    ///
    /// `Read` is `<(...)`; `Write` is `>(...)`.
    upstream::ProcessSubstitutionKind => ProcessSubstitutionKind {
        Read,
        Write,
    }
}

node_enum! {
    /// One item of a `CommandPrefix` or a `CommandSuffix`.
    CommandPrefixOrSuffixItem {
        /// A redirection.
        IoRedirect {
            redirect: Py<IoRedirect>
        },
        /// A word that is not an assignment.
        Word {
            word: Py<Word>
        },
        /// An assignment and the word it is parsed from.
        ///
        /// `word.loc` covers the assignment in the source. For an array
        /// assignment `word.value` is rebuilt from the parsed elements joined
        /// with single spaces: newlines and blanks between elements are gone,
        /// text inside an element is kept.
        AssignmentWord {
            assignment: Py<Assignment>,
            word: Py<Word>
        },
        /// `<(...)` or `>(...)`.
        ///
        /// `command.loc` starts at the `(`, not at the `<` or `>`.
        ProcessSubstitution {
            kind: Py<ProcessSubstitutionKind>,
            command: Py<SubshellCommand>
        },
    }
}

node_struct! {
    /// `name=value` or `name+=value`.
    ///
    /// `append` is true for `+=`. `loc` covers the whole assignment.
    Assignment {
        name: Py<AssignmentName>,
        value: Py<AssignmentValue>,
        append: bool,
        loc: Py<SourceSpan>,
    }
}

node_enum! {
    /// The target of an assignment.
    AssignmentName {
        /// A variable name.
        VariableName {
            name: String
        },
        /// `name[index]`.
        ///
        /// `index` is the unexpanded index text, quotes included.
        ArrayElementName {
            name: String,
            index: String
        },
    }
}

node_enum! {
    /// The value of an assignment; every word in it has `loc` set to `None`.
    AssignmentValue {
        /// A single word, empty for `name=`.
        Scalar {
            word: Py<Word>
        },
        /// A parenthesised array, `name=(...)`.
        ///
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

from_rust_struct!(upstream::CommandPrefix => CommandPrefix(items));

from_rust_struct!(upstream::CommandSuffix => CommandSuffix(items));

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
