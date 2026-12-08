from ._source import SourcePosition

class ParseError(ValueError):
    """A program failed to parse.

    `position` is the `SourcePosition` the error was detected near, or
    `None` when it was detected at the end of the input or the tokenizer
    had no position to report.
    """

    position: SourcePosition | None

class WordParseError(ValueError):
    """A word failed to parse. `input` is the text handed to the word parser."""

    input: str
