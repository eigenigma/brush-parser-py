use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::convert::from_rust_enum;
use crate::node::{node_enum, unit_enum};

unit_enum! {
    /// Whether a default, error or alternative form also tests for null.
    ///
    /// - `UnsetOrNull`: the colon forms `${x:-d}`, `${x:=d}`, `${x:?m}` and
    ///   `${x:+a}`.
    /// - `Unset`: `${x-d}`, `${x=d}`, `${x?m}` and `${x+a}`.
    upstream::ParameterTestType => ParameterTestType {
        UnsetOrNull,
        Unset,
    }
}

node_enum! {
    /// The parameter a `$x` or `${...}` form names.
    Parameter {
        /// `$N` or `${N}`, N >= 1; `$0` is `SpecialParameter.ShellName`.
        ///
        /// Unbraced, N is one digit (`$10` is `$1` followed by text `0`).
        Positional {
            index: u32
        },
        /// A special parameter; see `SpecialParameter`.
        Special {
            parameter: Py<SpecialParameter>
        },
        /// `$name` or `${name}`.
        Named {
            name: String
        },
        /// `${name[index]}`, `index` holding the unexpanded subscript text.
        ///
        /// With `sh_mode` true the parser never produces it: the `${...}`
        /// parses as text pieces, with any expansion inside it still parsed.
        NamedWithIndex {
            name: String,
            index: String
        },
        /// `${name[@]}` or `${name[*]}`, `concatenate` true for `*`.
        ///
        /// With `sh_mode` true the parser never produces it: the `${...}`
        /// parses as text pieces, with any expansion inside it still parsed.
        NamedWithAllIndices {
            name: String,
            concatenate: bool
        },
    }
}

node_enum! {
    /// A shell-maintained parameter.
    SpecialParameter {
        /// `$@` or `$*`, `concatenate` true for `*`.
        AllPositionalParameters {
            concatenate: bool
        },
        /// `$#`.
        PositionalParameterCount {},
        /// `$?`.
        LastExitStatus {},
        /// `$-`.
        CurrentOptionFlags {},
        /// `$$`.
        ProcessId {},
        /// `$!`.
        LastBackgroundProcessId {},
        /// `$0`.
        ShellName {},
    }
}

unit_enum! {
    /// Which matches a `ReplaceSubstring` form replaces.
    ///
    /// - `Prefix`: `${x/#p/r}`.
    /// - `Suffix`: `${x/%p/r}`.
    /// - `FirstOccurrence`: `${x/p/r}`.
    /// - `Anywhere`: `${x//p/r}`.
    upstream::SubstringMatchKind => SubstringMatchKind {
        Prefix,
        Suffix,
        FirstOccurrence,
        Anywhere,
    }
}

node_enum! {
    /// The `op` of a `${x@op}` transformation.
    ParameterTransformOp {
        /// `@u`.
        CapitalizeInitial {},
        /// `@E`.
        ExpandEscapeSequences {},
        /// `@K`, or `@k` with `separate_words` true.
        PossiblyQuoteWithArraysExpanded {
            separate_words: bool
        },
        /// `@P`.
        PromptExpand {},
        /// `@Q`.
        Quoted {},
        /// `@A`.
        ToAssignmentLogic {},
        /// `@a`.
        ToAttributeFlags {},
        /// `@L`.
        ToLowerCase {},
        /// `@U`.
        ToUpperCase {},
    }
}

from_rust_enum!(upstream::Parameter => Parameter {
    Positional(index),
    Special(parameter),
    Named(name),
    NamedWithIndex { name, index },
    NamedWithAllIndices { name, concatenate },
});

from_rust_enum!(upstream::SpecialParameter => SpecialParameter {
    AllPositionalParameters { concatenate },
    PositionalParameterCount,
    LastExitStatus,
    CurrentOptionFlags,
    ProcessId,
    LastBackgroundProcessId,
    ShellName,
});

from_rust_enum!(upstream::ParameterTransformOp => ParameterTransformOp {
    CapitalizeInitial,
    ExpandEscapeSequences,
    PossiblyQuoteWithArraysExpanded { separate_words },
    PromptExpand,
    Quoted,
    ToAssignmentLogic,
    ToAttributeFlags,
    ToLowerCase,
    ToUpperCase,
});
