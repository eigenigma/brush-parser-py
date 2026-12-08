use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::convert::{from_rust_enum, from_rust_unit_enum};
use crate::node::{node_enum, unit_enum};

unit_enum! {
    ParameterTestType {
        /// The `${x:-...}` forms: unset or null.
        UnsetOrNull,
        /// The `${x-...}` forms: unset only.
        Unset,
    }
}

node_enum! {
    Parameter {
        /// `$N`, with `index` holding N and `$0` counting as 0.
        Positional {
            index: u32
        },
        Special {
            parameter: Py<SpecialParameter>
        },
        Named {
            name: String
        },
        /// `name[index]`.
        NamedWithIndex {
            name: String,
            /// Unexpanded subscript text.
            index: String
        },
        /// `name[@]` or `name[*]`.
        NamedWithAllIndices {
            name: String,
            /// True for `*`, false for `@`.
            concatenate: bool
        },
    }
}

node_enum! {
    SpecialParameter {
        /// `$@` or `$*`.
        AllPositionalParameters {
            /// True for `*`, false for `@`.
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
    SubstringMatchKind {
        /// `${x/#pat/rep}`
        Prefix,
        /// `${x/%pat/rep}`
        Suffix,
        /// `${x/pat/rep}`
        FirstOccurrence,
        /// `${x//pat/rep}`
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
        /// `@Q` on arrays / `@K`; `separate_words` is true for `@k`.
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

from_rust_unit_enum!(upstream::ParameterTestType => ParameterTestType { UnsetOrNull, Unset });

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

from_rust_unit_enum!(upstream::SubstringMatchKind => SubstringMatchKind {
    Prefix,
    Suffix,
    FirstOccurrence,
    Anywhere,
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

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<ParameterTestType>()?;
    module.add_class::<Parameter>()?;
    module.add_class::<SpecialParameter>()?;
    module.add_class::<SubstringMatchKind>()?;
    module.add_class::<ParameterTransformOp>()
}
