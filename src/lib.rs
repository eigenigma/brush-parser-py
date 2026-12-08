//! Python binding for the `brush-parser` crate: the parse entry points and one
//! frozen class per upstream AST type they return.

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

    /// Parse a whole program.
    ///
    /// Returns a `Program`. Every `SourceSpan` in it holds char indices into
    /// `text`. Each `Word.value` is unparsed text: a here-document body is
    /// literal when `IoHereDocument.requires_expansion` is false, and text for
    /// `parse_heredoc` when it is true; any other word is text for `parse_word`.
    ///
    /// `enable_extended_globbing` reads extglob patterns such as `@(a|b)`.
    /// `sh_mode` turns off bash extensions, such as `[[ ... ]]`, compound array
    /// assignments like `a=(1 2)`, process substitution and the `<<<`, `&>` and
    /// `|&` operators. `posix_mode`, `tilde_expansion_at_word_start` and
    /// `tilde_expansion_after_colon` have no effect here.
    ///
    /// Raises `ParseError`.
    parse_program(text) -> Py<Program>,
    |text: &str, options: &ParserOptions| Parser::new(text.as_bytes(), options).parse_program(),
    errors::parse_error;

    /// Parse a word into its pieces.
    ///
    /// Returns a tuple of `WordPieceWithSource`, whose `start` and `end` are char
    /// indices into `word`. An empty `word` gives an empty tuple.
    ///
    /// `sh_mode` turns off bash parameter expansions, such as `${!x}`, `${x[1]}`
    /// and `${x/a/b}`, which then parse as text. `tilde_expansion_at_word_start`
    /// and `tilde_expansion_after_colon` parse a `~` at the start of `word` or
    /// after a `:` as a tilde expansion. `enable_extended_globbing` decides
    /// whether `@(...)` and its like inside a command substitution are patterns,
    /// which can move where the substitution ends: `$(echo @(#))` parses only
    /// with it on. `posix_mode` has no effect here.
    ///
    /// Raises `WordParseError` with `input` set to `word`. Upstream caches the
    /// last 64 results globally.
    parse_word(word) -> Seq<Py<WordPieceWithSource>>,
    brush_parser::word::parse,
    errors::word_parse_error;

    /// Parse a here-document body into its pieces.
    ///
    /// Returns a tuple of `WordPieceWithSource`, whose `start` and `end` are char
    /// indices into `word`. Quotes and `~` in `word` are text.
    ///
    /// `sh_mode` turns off bash parameter expansions, such as `${!x}`, `${x[1]}`
    /// and `${x/a/b}`, which then parse as text. `enable_extended_globbing`
    /// decides whether `@(...)` and its like inside a command substitution are
    /// patterns, which can move where the substitution ends: `$(echo @(#))`
    /// parses only with it on. The other options have no effect here.
    ///
    /// Raises `WordParseError` with `input` set to `word`.
    parse_heredoc(word) -> Seq<Py<WordPieceWithSource>>,
    brush_parser::word::parse_heredoc,
    errors::word_parse_error;

    /// Parse the parameter a `${...}` expansion names.
    ///
    /// Returns a `Parameter`. `word` is the parameter alone, such as `x`, `x[1]`,
    /// `@` or `3`, without the `$`, the braces or any operator.
    ///
    /// `sh_mode` turns off array parameters such as `x[1]` and `x[@]`.
    /// `enable_extended_globbing` decides whether `@(...)` and its like inside a
    /// command substitution are patterns, which can move where the substitution
    /// ends: `x[$(echo @(#))]` parses only with it on. The other options have no
    /// effect here.
    ///
    /// Raises `WordParseError` with `input` set to `word`.
    parse_parameter(word) -> Py<Parameter>,
    brush_parser::word::parse_parameter,
    errors::word_parse_error;

    /// Split a word into brace expressions and the text around them.
    ///
    /// Returns a tuple of `BraceExpressionOrText`; a word without a brace
    /// expression is a single `Text`. Returns `None` when no piece parses at the
    /// start of `word`, as for an empty `word`, `'x` or `$(x`.
    ///
    /// `sh_mode` turns off bash parameter expansions, so their braces can split:
    /// `${x,,}` gives `$` and a brace expression. `enable_extended_globbing`
    /// decides whether `@(...)` and its like inside a command substitution are
    /// patterns, which can move where the substitution ends: `$(echo @(#))`
    /// parses only with it on. `posix_mode`, `tilde_expansion_at_word_start` and
    /// `tilde_expansion_after_colon` have no effect here.
    ///
    /// Raises `WordParseError` with `input` set to `word`, including when pieces
    /// parse but do not reach the end, as in `a'` or `$"` (where `$` alone is
    /// text).
    parse_brace_expansions(word) -> Option<Seq<Py<BraceExpressionOrText>>>,
    brush_parser::word::parse_brace_expansions,
    errors::word_parse_error;
}

/// The compiled half of `brush_parser`, which re-exports every public name.
///
/// `parse_program` parses a whole program; `parse_word`, `parse_heredoc`,
/// `parse_parameter` and `parse_brace_expansions` parse the text of one word
/// or here-document body. They return frozen, unhashable nodes that compare
/// structurally with `==`, survive `copy` and `pickle`, and support `match`.
/// An enum whose variants carry fields is a base class with one nested final
/// subclass per variant; a unit-only enum's members are class attributes.
/// Positions count chars, not bytes.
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
