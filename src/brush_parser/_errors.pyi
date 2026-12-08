from ._source import SourcePosition

class ParseError(ValueError):
    """A program failed to parse.

    `position` is the `SourcePosition` in the text handed to
    `parse_program` where the parser or the tokenizer stopped, or `None`
    when the parser ran into the end of the input; the message is then
    `syntax error at end of input`.

    Only a raised error has `position`; one built by hand lacks it.
    """

    position: SourcePosition | None

class WordParseError(ValueError):
    """A word failed to parse.

    `input` is the `word` handed to the entry point. The message names the
    input and ends in `error at L:C: expected ...`, where `L` is the 1-based
    line and `C` the 1-based column, counted in chars.

    Only a raised error has `input`; one built by hand lacks it.
    """

    input: str
