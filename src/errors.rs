use pyo3::create_exception;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

use crate::convert::{Conversion, FromRust};
use crate::source::SourcePosition;

create_exception!(
    brush_parser._core,
    ParseError,
    PyValueError,
    "A program failed to parse.\n\n\
     `position` is the `SourcePosition` in the text handed to\n\
     `parse_program` where the parser or the tokenizer stopped, or `None`\n\
     when the parser ran into the end of the input; the message is then\n\
     `syntax error at end of input`.\n\n\
     Only a raised error has `position`; one built by hand lacks it."
);

create_exception!(
    brush_parser._core,
    WordParseError,
    PyValueError,
    "A word failed to parse.\n\n\
     `input` is the `word` handed to the entry point. The message names the\n\
     input and ends in `error at L:C: expected ...`, where `L` is the 1-based\n\
     line and `C` the 1-based column, counted in chars.\n\n\
     Only a raised error has `input`; one built by hand lacks it."
);

pub fn parse_error(cx: &Conversion<'_, '_>, error: &brush_parser::ParseError) -> PyErr {
    let position = match error {
        brush_parser::ParseError::ParsingNear(position) => Some(position),
        brush_parser::ParseError::Tokenizing { position, .. } => position.as_ref(),
        brush_parser::ParseError::ParsingAtEndOfInput => None,
        _ => None,
    };
    let position = position
        .map(|position| Py::<SourcePosition>::from_rust(cx, position))
        .transpose();
    with_attribute(
        cx.py(),
        ParseError::new_err(error.to_string()),
        "position",
        position,
    )
}

/// The message appends the PEG diagnostic that upstream keeps out of its
/// `Display` text, when the variant carries one.
pub fn word_parse_error(cx: &Conversion<'_, '_>, error: &brush_parser::WordParseError) -> PyErr {
    use brush_parser::WordParseError as Upstream;
    let message = match error {
        Upstream::ArithmeticExpression(location)
        | Upstream::Pattern(location)
        | Upstream::Prompt(location)
        | Upstream::Parameter(_, location)
        | Upstream::BraceExpansion(_, location)
        | Upstream::Word(_, location) => format!("{error}: {location}"),
        _ => error.to_string(),
    };
    with_attribute(
        cx.py(),
        WordParseError::new_err(message),
        "input",
        Ok(cx.text()),
    )
}

fn with_attribute<'py, T: IntoPyObject<'py>>(
    py: Python<'py>,
    exception: PyErr,
    name: &str,
    value: PyResult<T>,
) -> PyErr {
    match value.and_then(|value| exception.value(py).setattr(name, value)) {
        Ok(()) => exception,
        Err(failure) => failure,
    }
}

#[cfg(test)]
mod tests {
    use pyo3::exceptions::PyRuntimeError;
    use pyo3::prelude::*;

    use super::parse_error;
    use crate::convert::Conversion;

    #[test]
    fn parse_error_with_an_invalid_offset_raises_runtime_error() {
        Python::initialize();
        Python::attach(|py| {
            let cx = Conversion::new(py, "\u{e9}");
            let upstream = brush_parser::ParseError::ParsingNear(brush_parser::SourcePosition {
                byte_offset: 1,
                line: 1,
                column: 2,
            });
            let expected = cx
                .char_index(1)
                .err()
                .map(|failure| failure.value(py).to_string());
            let error = parse_error(&cx, &upstream);
            let raised = error.value(py);
            assert!(error.is_instance_of::<PyRuntimeError>(py));
            assert!(error.cause(py).is_none());
            assert!(
                raised
                    .getattr("__context__")
                    .is_ok_and(|context| context.is_none())
            );
            assert_eq!(Some(raised.to_string()), expected);
        });
    }
}
