use brush_parser::word as upstream;
use pyo3::prelude::*;

use crate::ast::words::UnexpandedArithmeticExpr;
use crate::convert::from_rust_enum;
use crate::node::node_enum;
use crate::word::parameters::{
    Parameter, ParameterTestType, ParameterTransformOp, SubstringMatchKind,
};

node_enum! {
    /// Defaults, messages, patterns and replacements are unexpanded text.
    ///
    /// Every variant that names a parameter also carries `indirect`, true for
    /// the `${!x...}` forms.
    ParameterExpr {
        /// `$x` or `${x}`.
        Parameter {
            parameter: Py<Parameter>,
            indirect: bool
        },
        /// `${x:-default}` / `${x-default}`.
        UseDefaultValues {
            parameter: Py<Parameter>,
            indirect: bool,
            test_type: Py<ParameterTestType>,
            default_value: Option<String>
        },
        /// `${x:=default}` / `${x=default}`.
        AssignDefaultValues {
            parameter: Py<Parameter>,
            indirect: bool,
            test_type: Py<ParameterTestType>,
            default_value: Option<String>
        },
        /// `${x:?message}` / `${x?message}`.
        IndicateErrorIfNullOrUnset {
            parameter: Py<Parameter>,
            indirect: bool,
            test_type: Py<ParameterTestType>,
            error_message: Option<String>
        },
        /// `${x:+alternative}` / `${x+alternative}`.
        UseAlternativeValue {
            parameter: Py<Parameter>,
            indirect: bool,
            test_type: Py<ParameterTestType>,
            alternative_value: Option<String>
        },
        /// `${#x}`.
        ParameterLength {
            parameter: Py<Parameter>,
            indirect: bool
        },
        /// `${x%pattern}`.
        RemoveSmallestSuffixPattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x%%pattern}`.
        RemoveLargestSuffixPattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x#pattern}`.
        RemoveSmallestPrefixPattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x##pattern}`.
        RemoveLargestPrefixPattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x:offset}` / `${x:offset:length}`.
        Substring {
            parameter: Py<Parameter>,
            indirect: bool,
            offset: Py<UnexpandedArithmeticExpr>,
            length: Option<Py<UnexpandedArithmeticExpr>>
        },
        /// `${x@op}`.
        Transform {
            parameter: Py<Parameter>,
            indirect: bool,
            op: Py<ParameterTransformOp>
        },
        /// `${x^pattern}`.
        UppercaseFirstChar {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x^^pattern}`.
        UppercasePattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x,pattern}`.
        LowercaseFirstChar {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x,,pattern}`.
        LowercasePattern {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: Option<String>
        },
        /// `${x/pattern/replacement}` and its `#`, `%` and `//` forms.
        ReplaceSubstring {
            parameter: Py<Parameter>,
            indirect: bool,
            pattern: String,
            /// `None` deletes the matches.
            replacement: Option<String>,
            match_kind: Py<SubstringMatchKind>
        },
        /// `${!prefix@}` / `${!prefix*}`.
        VariableNames {
            prefix: String,
            /// True for `*`, false for `@`.
            concatenate: bool
        },
        /// `${!name[@]}` / `${!name[*]}`.
        MemberKeys {
            variable_name: String,
            /// True for `*`, false for `@`.
            concatenate: bool
        },
    }
}

from_rust_enum!(upstream::ParameterExpr => ParameterExpr {
    Parameter { parameter, indirect },
    UseDefaultValues { parameter, indirect, test_type, default_value },
    AssignDefaultValues { parameter, indirect, test_type, default_value },
    IndicateErrorIfNullOrUnset { parameter, indirect, test_type, error_message },
    UseAlternativeValue { parameter, indirect, test_type, alternative_value },
    ParameterLength { parameter, indirect },
    RemoveSmallestSuffixPattern { parameter, indirect, pattern },
    RemoveLargestSuffixPattern { parameter, indirect, pattern },
    RemoveSmallestPrefixPattern { parameter, indirect, pattern },
    RemoveLargestPrefixPattern { parameter, indirect, pattern },
    Substring { parameter, indirect, offset, length },
    Transform { parameter, indirect, op },
    UppercaseFirstChar { parameter, indirect, pattern },
    UppercasePattern { parameter, indirect, pattern },
    LowercaseFirstChar { parameter, indirect, pattern },
    LowercasePattern { parameter, indirect, pattern },
    ReplaceSubstring { parameter, indirect, pattern, replacement, match_kind },
    VariableNames { prefix, concatenate },
    MemberKeys { variable_name, concatenate },
});

pub fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<ParameterExpr>()
}
