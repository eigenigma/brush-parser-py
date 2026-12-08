"""The compiled half of `brush_parser`, which re-exports every public name.

`parse_program` parses a whole program; `parse_word`, `parse_heredoc`,
`parse_parameter` and `parse_brace_expansions` parse the text of one word
or here-document body. They return frozen, unhashable nodes that compare
structurally with `==`, survive `copy` and `pickle`, and support `match`.
An enum whose variants carry fields is a base class with one nested final
subclass per variant; a unit-only enum's members are class attributes.
Positions count chars, not bytes.
"""

from typing import Final

from ._ast_clauses import (
    ArithmeticForClauseCommand,
    CaseClauseCommand,
    CaseItem,
    CaseItemPostAction,
    ElseClause,
    ForClauseCommand,
    IfClauseCommand,
    WhileOrUntilClauseCommand,
)
from ._ast_commands import (
    Assignment,
    AssignmentName,
    AssignmentValue,
    Command,
    CommandPrefix,
    CommandPrefixOrSuffixItem,
    CommandSuffix,
    ProcessSubstitutionKind,
    SimpleCommand,
)
from ._ast_compound import (
    ArithmeticCommand,
    BraceGroupCommand,
    CompoundCommand,
    CoprocessCommand,
    DoGroupCommand,
    FunctionBody,
    FunctionDefinition,
    SubshellCommand,
)
from ._ast_extended_test import (
    BinaryPredicate,
    ExtendedTestExpr,
    ExtendedTestExprCommand,
    UnaryPredicate,
)
from ._ast_lists import (
    AndOr,
    AndOrList,
    CompoundList,
    CompoundListItem,
    Pipeline,
    PipelineTimed,
    Program,
    SeparatorOperator,
)
from ._ast_redirects import (
    IoFileRedirectKind,
    IoFileRedirectTarget,
    IoHereDocument,
    IoRedirect,
    RedirectList,
)
from ._ast_words import UnexpandedArithmeticExpr, Word
from ._errors import ParseError, WordParseError
from ._source import SourcePosition, SourceSpan
from ._word_brace import BraceExpressionMember, BraceExpressionOrText
from ._word_expressions import ParameterExpr
from ._word_parameters import (
    Parameter,
    ParameterTestType,
    ParameterTransformOp,
    SpecialParameter,
    SubstringMatchKind,
)
from ._word_pieces import (
    TildeExpr,
    WordPiece,
    WordPieceWithSource,
)

__all__ = [
    "BRUSH_PARSER_VERSION",
    "AndOr",
    "AndOrList",
    "ArithmeticCommand",
    "ArithmeticForClauseCommand",
    "Assignment",
    "AssignmentName",
    "AssignmentValue",
    "BinaryPredicate",
    "BraceExpressionMember",
    "BraceExpressionOrText",
    "BraceGroupCommand",
    "CaseClauseCommand",
    "CaseItem",
    "CaseItemPostAction",
    "Command",
    "CommandPrefix",
    "CommandPrefixOrSuffixItem",
    "CommandSuffix",
    "CompoundCommand",
    "CompoundList",
    "CompoundListItem",
    "CoprocessCommand",
    "DoGroupCommand",
    "ElseClause",
    "ExtendedTestExpr",
    "ExtendedTestExprCommand",
    "ForClauseCommand",
    "FunctionBody",
    "FunctionDefinition",
    "IfClauseCommand",
    "IoFileRedirectKind",
    "IoFileRedirectTarget",
    "IoHereDocument",
    "IoRedirect",
    "Parameter",
    "ParameterExpr",
    "ParameterTestType",
    "ParameterTransformOp",
    "ParseError",
    "Pipeline",
    "PipelineTimed",
    "ProcessSubstitutionKind",
    "Program",
    "RedirectList",
    "SeparatorOperator",
    "SimpleCommand",
    "SourcePosition",
    "SourceSpan",
    "SpecialParameter",
    "SubshellCommand",
    "SubstringMatchKind",
    "TildeExpr",
    "UnaryPredicate",
    "UnexpandedArithmeticExpr",
    "WhileOrUntilClauseCommand",
    "Word",
    "WordParseError",
    "WordPiece",
    "WordPieceWithSource",
    "parse_brace_expansions",
    "parse_heredoc",
    "parse_parameter",
    "parse_program",
    "parse_word",
]

BRUSH_PARSER_VERSION: Final[str]

def parse_program(
    text: str,
    *,
    enable_extended_globbing: bool = True,
    posix_mode: bool = False,
    sh_mode: bool = False,
    tilde_expansion_at_word_start: bool = True,
    tilde_expansion_after_colon: bool = False,
) -> Program:
    """Parse a whole program.

    Returns a `Program`. Every `SourceSpan` in it holds char indices into
    `text`. Each `Word.value` is unparsed text: a here-document body is
    literal when `IoHereDocument.requires_expansion` is false, and text for
    `parse_heredoc` when it is true; any other word is text for `parse_word`.

    `enable_extended_globbing` reads extglob patterns such as `@(a|b)`.
    `sh_mode` turns off bash extensions, such as `[[ ... ]]`, compound array
    assignments like `a=(1 2)`, process substitution and the `<<<`, `&>` and
    `|&` operators. `posix_mode`, `tilde_expansion_at_word_start` and
    `tilde_expansion_after_colon` have no effect here.

    Raises `ParseError`.
    """

def parse_word(
    word: str,
    *,
    enable_extended_globbing: bool = True,
    posix_mode: bool = False,
    sh_mode: bool = False,
    tilde_expansion_at_word_start: bool = True,
    tilde_expansion_after_colon: bool = False,
) -> tuple[WordPieceWithSource, ...]:
    """Parse a word into its pieces.

    Returns a tuple of `WordPieceWithSource`, whose `start` and `end` are char
    indices into `word`. An empty `word` gives an empty tuple.

    `sh_mode` turns off bash parameter expansions, such as `${!x}`, `${x[1]}`
    and `${x/a/b}`, which then parse as text. `tilde_expansion_at_word_start`
    and `tilde_expansion_after_colon` parse a `~` at the start of `word` or
    after a `:` as a tilde expansion. `enable_extended_globbing` decides
    whether `@(...)` and its like inside a command substitution are patterns,
    which can move where the substitution ends: `$(echo @(#))` parses only
    with it on. `posix_mode` has no effect here.

    Raises `WordParseError` with `input` set to `word`. Upstream caches the
    last 64 results globally.
    """

def parse_heredoc(
    word: str,
    *,
    enable_extended_globbing: bool = True,
    posix_mode: bool = False,
    sh_mode: bool = False,
    tilde_expansion_at_word_start: bool = True,
    tilde_expansion_after_colon: bool = False,
) -> tuple[WordPieceWithSource, ...]:
    """Parse a here-document body into its pieces.

    Returns a tuple of `WordPieceWithSource`, whose `start` and `end` are char
    indices into `word`. Quotes and `~` in `word` are text.

    `sh_mode` turns off bash parameter expansions, such as `${!x}`, `${x[1]}`
    and `${x/a/b}`, which then parse as text. `enable_extended_globbing`
    decides whether `@(...)` and its like inside a command substitution are
    patterns, which can move where the substitution ends: `$(echo @(#))`
    parses only with it on. The other options have no effect here.

    Raises `WordParseError` with `input` set to `word`.
    """

def parse_parameter(
    word: str,
    *,
    enable_extended_globbing: bool = True,
    posix_mode: bool = False,
    sh_mode: bool = False,
    tilde_expansion_at_word_start: bool = True,
    tilde_expansion_after_colon: bool = False,
) -> Parameter:
    """Parse the parameter a `${...}` expansion names.

    Returns a `Parameter`. `word` is the parameter alone, such as `x`, `x[1]`,
    `@` or `3`, without the `$`, the braces or any operator.

    `sh_mode` turns off array parameters such as `x[1]` and `x[@]`.
    `enable_extended_globbing` decides whether `@(...)` and its like inside a
    command substitution are patterns, which can move where the substitution
    ends: `x[$(echo @(#))]` parses only with it on. The other options have no
    effect here.

    Raises `WordParseError` with `input` set to `word`.
    """

def parse_brace_expansions(
    word: str,
    *,
    enable_extended_globbing: bool = True,
    posix_mode: bool = False,
    sh_mode: bool = False,
    tilde_expansion_at_word_start: bool = True,
    tilde_expansion_after_colon: bool = False,
) -> tuple[BraceExpressionOrText, ...] | None:
    """Split a word into brace expressions and the text around them.

    Returns a tuple of `BraceExpressionOrText`; a word without a brace
    expression is a single `Text`. Returns `None` when no piece parses at the
    start of `word`, as for an empty `word`, `'x` or `$(x`.

    `sh_mode` turns off bash parameter expansions, so their braces can split:
    `${x,,}` gives `$` and a brace expression. `enable_extended_globbing`
    decides whether `@(...)` and its like inside a command substitution are
    patterns, which can move where the substitution ends: `$(echo @(#))`
    parses only with it on. `posix_mode`, `tilde_expansion_at_word_start` and
    `tilde_expansion_after_colon` have no effect here.

    Raises `WordParseError` with `input` set to `word`, including when pieces
    parse but do not reach the end, as in `a'` or `$"` (where `$` alone is
    text).
    """
