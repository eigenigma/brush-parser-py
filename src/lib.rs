//! Python binding for the `brush-parser` crate: every module below mirrors an
//! upstream module with one class per upstream type.

mod ast;
mod convert;
mod errors;
mod node;
mod offsets;
mod seq;
mod source;
mod word;

use brush_parser::{Parser, ParserImpl, ParserOptions};
use pyo3::prelude::*;

pub use crate::_core::BRUSH_PARSER_VERSION;

use crate::ast::lists::Program;
use crate::convert::{Conversion, FromRust};
use crate::seq::Seq;
use crate::word::brace::BraceExpressionOrText;
use crate::word::parameters::Parameter;
use crate::word::pieces::WordPieceWithSource;

macro_rules! parse_entry_points {
    ($options:tt; $(
        $(#[$meta:meta])*
        $name:ident($input:ident) -> $output:ty,
        $parse:expr, $error:path;
    )+) => {
        parse_entry_points!(@defaults $options);
        $(parse_entry_points!(@entry $options $(#[$meta])*
            $name($input) -> $output, $parse, $error
        );)+
    };
    (@defaults { $($option:ident = $default:tt),+ $(,)? }) => {
        const PARSER_DEFAULTS: ParserOptions = ParserOptions {
            $($option: $default,)+
            parser_impl: ParserImpl::Peg,
        };
    };
    (@entry { $($option:ident = $default:tt),+ $(,)? }
        $(#[$meta:meta])*
        $name:ident($input:ident) -> $output:ty,
        $parse:expr, $error:path
    ) => {
        $(#[$meta])*
        #[pyfunction]
        #[pyo3(signature = ($input, *, $($option = $default),+))]
        fn $name(py: Python<'_>, $input: &str, $($option: bool),+) -> PyResult<$output> {
            let options = ParserOptions {
                $($option,)+
                parser_impl: PARSER_DEFAULTS.parser_impl,
            };
            let parse = $parse;
            let parsed = py.detach(|| parse($input, &options));
            let cx = Conversion::new(py, $input);
            match parsed {
                Ok(value) => FromRust::from_rust(&cx, &value),
                Err(error) => Err($error(&cx, &error)),
            }
        }
    };
}

parse_entry_points! {
    {
        enable_extended_globbing = true,
        posix_mode = false,
        sh_mode = false,
        tilde_expansion_at_word_start = true,
        tilde_expansion_after_colon = false,
    };

    /// Raises `ParseError`.
    ///
    /// The keyword options mirror upstream `ParserOptions` and its defaults,
    /// as they do on every entry point here.
    parse_program(text) -> Py<Program>,
    |text: &str, options: &ParserOptions| Parser::new(text.as_bytes(), options).parse_program(),
    errors::parse_error;

    /// Piece offsets are char indices into `word`.
    ///
    /// Raises `WordParseError` with `input` set to `word`. Upstream caches the
    /// last 64 results globally.
    parse_word(word) -> Seq<Py<WordPieceWithSource>>,
    brush_parser::word::parse,
    errors::word_parse_error;

    /// Quotes in `word` are literal characters.
    ///
    /// Raises `WordParseError` with `input` set to `word`.
    parse_heredoc(word) -> Seq<Py<WordPieceWithSource>>,
    brush_parser::word::parse_heredoc,
    errors::word_parse_error;

    /// `word` is the text inside a `${...}` reference.
    ///
    /// Raises `WordParseError` with `input` set to `word`.
    parse_parameter(word) -> Py<Parameter>,
    brush_parser::word::parse_parameter,
    errors::word_parse_error;

    /// `None` when the word holds no expansion.
    ///
    /// Raises `WordParseError` with `input` set to `word`.
    parse_brace_expansions(word) -> Option<Seq<Py<BraceExpressionOrText>>>,
    brush_parser::word::parse_brace_expansions,
    errors::word_parse_error;
}

#[pymodule]
mod _core {
    use pyo3::prelude::*;

    #[pymodule_export]
    use super::{
        parse_brace_expansions, parse_heredoc, parse_parameter, parse_program, parse_word,
    };

    #[pymodule_export]
    use crate::ast::clauses::{
        ArithmeticForClauseCommand, CaseClauseCommand, CaseItem, CaseItemPostAction, ElseClause,
        ForClauseCommand, IfClauseCommand, WhileOrUntilClauseCommand,
    };
    #[pymodule_export]
    use crate::ast::commands::{
        Assignment, AssignmentName, AssignmentValue, Command, CommandPrefix,
        CommandPrefixOrSuffixItem, CommandSuffix, ProcessSubstitutionKind, SimpleCommand,
    };
    #[pymodule_export]
    use crate::ast::compound::{
        ArithmeticCommand, BraceGroupCommand, CompoundCommand, CoprocessCommand, DoGroupCommand,
        FunctionBody, FunctionDefinition, SubshellCommand,
    };
    #[pymodule_export]
    use crate::ast::extended_test::{
        BinaryPredicate, ExtendedTestExpr, ExtendedTestExprCommand, UnaryPredicate,
    };
    #[pymodule_export]
    use crate::ast::lists::{
        AndOr, AndOrList, CompoundList, CompoundListItem, Pipeline, PipelineTimed, Program,
        SeparatorOperator,
    };
    #[pymodule_export]
    use crate::ast::redirects::{
        IoFileRedirectKind, IoFileRedirectTarget, IoHereDocument, IoRedirect, RedirectList,
    };
    #[pymodule_export]
    use crate::ast::words::{UnexpandedArithmeticExpr, Word};
    #[pymodule_export]
    use crate::errors::{ParseError, WordParseError};
    #[pymodule_export]
    use crate::source::{SourcePosition, SourceSpan};
    #[pymodule_export]
    use crate::word::brace::{BraceExpressionMember, BraceExpressionOrText};
    #[pymodule_export]
    use crate::word::expressions::ParameterExpr;
    #[pymodule_export]
    use crate::word::parameters::{
        Parameter, ParameterTestType, ParameterTransformOp, SpecialParameter, SubstringMatchKind,
    };
    #[pymodule_export]
    use crate::word::pieces::{TildeExpr, WordPiece, WordPieceWithSource};

    /// Exact, because `Cargo.toml` pins `brush-parser` with `=`.
    #[pymodule_export]
    pub const BRUSH_PARSER_VERSION: &str = "0.5.0";

    #[pymodule_init]
    fn init(module: &Bound<'_, PyModule>) -> PyResult<()> {
        let py = module.py();
        BinaryPredicate::cache_members(py)?;
        CaseItemPostAction::cache_members(py)?;
        IoFileRedirectKind::cache_members(py)?;
        ParameterTestType::cache_members(py)?;
        ProcessSubstitutionKind::cache_members(py)?;
        SeparatorOperator::cache_members(py)?;
        SubstringMatchKind::cache_members(py)?;
        UnaryPredicate::cache_members(py)
    }
}

#[cfg(test)]
mod tests {
    use brush_parser::ParserOptions;

    use super::{BRUSH_PARSER_VERSION, PARSER_DEFAULTS};

    #[test]
    fn version_constant_matches_cargo_pin() {
        let manifest = include_str!("../Cargo.toml");
        let pin = format!("brush-parser = \"={BRUSH_PARSER_VERSION}\"");
        assert!(manifest.contains(&pin), "Cargo.toml must pin {pin}");
    }

    #[test]
    fn entry_point_defaults_match_upstream() {
        assert!(PARSER_DEFAULTS == ParserOptions::default());
    }
}
