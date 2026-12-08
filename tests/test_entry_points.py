import inspect
from collections.abc import Callable

import pytest

from brush_parser import _core as core
from tests._helpers import (
    E_ACUTE,
    first_command,
    list_item,
    named,
    narrow,
    pipeline,
    prefixed,
    program,
    simple,
    span,
    suffix_items,
    text_piece,
    word,
)

DEFAULTS = {
    "enable_extended_globbing": True,
    "posix_mode": False,
    "sh_mode": False,
    "tilde_expansion_at_word_start": True,
    "tilde_expansion_after_colon": False,
}


@pytest.mark.parametrize(
    ("function", "first"),
    [
        (core.parse_program, "text"),
        (core.parse_word, "word"),
        (core.parse_heredoc, "word"),
        (core.parse_parameter, "word"),
        (core.parse_brace_expansions, "word"),
    ],
)
def test_options_are_keyword_only_with_upstream_defaults(function, first):
    parameters = inspect.signature(function).parameters
    assert next(iter(parameters)) == first
    assert parameters[first].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    options = {
        name: parameter.default
        for name, parameter in parameters.items()
        if parameter.kind is inspect.Parameter.KEYWORD_ONLY
    }
    assert options == DEFAULTS


EXTGLOB_SUBSTITUTION = "$(echo @(#))"
TILDE_OPTIONS = ("tilde_expansion_at_word_start", "tilde_expansion_after_colon")


@pytest.mark.parametrize(
    ("function", "text", "inert"),
    [
        (core.parse_program, "a=:~/b ~/c $x", ("posix_mode", *TILDE_OPTIONS)),
        (core.parse_word, "~/a a:~/b @(a|b) ${x[1]}", ("posix_mode",)),
        (core.parse_heredoc, "~/a a:~/b @(a|b) $x", ("posix_mode", *TILDE_OPTIONS)),
        (core.parse_parameter, "x[~/a:~/b]", ("posix_mode", *TILDE_OPTIONS)),
        (core.parse_brace_expansions, "~/{a,b} a:~/c", ("posix_mode", *TILDE_OPTIONS)),
    ],
)
def test_options_documented_as_inert_change_nothing(
    function: Callable[..., object], text: str, inert: tuple[str, ...]
):
    expected = function(text)
    for option in inert:
        assert function(text, **{option: not DEFAULTS[option]}) == expected, option


SUBSTITUTION = (
    core.WordPieceWithSource(
        core.WordPiece.CommandSubstitution("echo @(#)"), 0, len(EXTGLOB_SUBSTITUTION)
    ),
)


@pytest.mark.parametrize(
    ("function", "text", "parsed"),
    [
        (core.parse_word, EXTGLOB_SUBSTITUTION, SUBSTITUTION),
        (core.parse_heredoc, EXTGLOB_SUBSTITUTION, SUBSTITUTION),
        (
            core.parse_parameter,
            f"x[{EXTGLOB_SUBSTITUTION}]",
            core.Parameter.NamedWithIndex("x", EXTGLOB_SUBSTITUTION),
        ),
    ],
)
def test_extended_globbing_decides_where_a_substitution_ends(function, text, parsed):
    assert function(text) == parsed
    with pytest.raises(core.WordParseError):
        function(text, enable_extended_globbing=False)


def test_extended_globbing_decides_whether_a_brace_piece_parses():
    text = EXTGLOB_SUBSTITUTION
    assert core.parse_brace_expansions(text) == (core.BraceExpressionOrText.Text(text),)
    assert core.parse_brace_expansions(text, enable_extended_globbing=False) is None


def test_program_spans_index_the_text_and_words_stay_unparsed():
    assert first_command("echo $x") == simple(
        word("echo", 0), core.CommandPrefixOrSuffixItem.Word(word("$x", 5))
    )


def here_document(text: str) -> core.IoHereDocument:
    redirect = narrow(suffix_items(text)[0], core.CommandPrefixOrSuffixItem.IoRedirect)
    return narrow(redirect.redirect, core.IoRedirect.HereDocument).document


def test_expanding_here_document_body_is_text_for_parse_heredoc():
    document = here_document("cat <<EOF\nit's $x\nEOF\n")
    assert document.requires_expansion
    assert core.parse_heredoc(document.doc.value) == (
        text_piece("it's ", 0),
        core.WordPieceWithSource(named("x"), 5, 7),
        text_piece("\n", 7),
    )
    with pytest.raises(core.WordParseError):
        core.parse_word(document.doc.value)


def test_quoted_delimiter_leaves_the_here_document_body_literal():
    text = "cat <<'END'\n$(\nEND\n"
    document = here_document(text)
    assert document == core.IoHereDocument(
        remove_tabs=False,
        requires_expansion=False,
        here_end=word("'END'", 6),
        doc=core.Word(
            "$(\n",
            core.SourceSpan(
                core.SourcePosition(12, 2, 1), core.SourcePosition(19, 4, 1)
            ),
        ),
    )
    with pytest.raises(core.WordParseError):
        core.parse_heredoc(document.doc.value)


def test_extended_globbing_reaches_the_tokenizer():
    assert first_command("echo @(a|b)") == simple(
        word("echo", 0), core.CommandPrefixOrSuffixItem.Word(word("@(a|b)", 5))
    )
    with pytest.raises(core.ParseError):
        core.parse_program("echo @(a|b)", enable_extended_globbing=False)


@pytest.mark.parametrize("text", ["a=(1 2)", "cat <(x)", "cat <<< x", "a |& b"])
def test_sh_mode_rejects_bash_syntax_in_programs(text):
    core.parse_program(text)
    with pytest.raises(core.ParseError):
        core.parse_program(text, sh_mode=True)


def test_sh_mode_keeps_array_element_assignments():
    assignment = core.Assignment(
        core.AssignmentName.ArrayElementName("x", "1"),
        core.AssignmentValue.Scalar(core.Word("hi", None)),
        append=False,
        loc=span(0, 7),
    )
    item = core.CommandPrefixOrSuffixItem.AssignmentWord(assignment, word("x[1]=hi", 0))
    assert first_command("x[1]=hi", sh_mode=True) == prefixed(item)


def test_sh_mode_reads_ampersand_redirect_as_background_then_redirect():
    redirect = core.IoRedirect.File(
        None,
        core.IoFileRedirectKind.Write,
        core.IoFileRedirectTarget.Filename(word("f", 5)),
    )
    assert core.parse_program("a &> f", sh_mode=True) == program(
        list_item(
            pipeline(simple(word("a", 0))), separator=core.SeparatorOperator.Async
        ),
        list_item(
            pipeline(prefixed(core.CommandPrefixOrSuffixItem.IoRedirect(redirect)))
        ),
    )


def test_sh_mode_reads_double_brackets_as_a_command_name():
    command = first_command("[[ x ]]", sh_mode=True)
    assert command == simple(
        word("[[", 0),
        core.CommandPrefixOrSuffixItem.Word(word("x", 3)),
        core.CommandPrefixOrSuffixItem.Word(word("]]", 5)),
    )


def test_empty_word_has_no_pieces():
    assert core.parse_word("") == ()


@pytest.mark.parametrize("function", [core.parse_word, core.parse_heredoc])
@pytest.mark.parametrize(
    ("text", "expr"),
    [
        (
            "${!x}",
            core.ParameterExpr.Parameter(core.Parameter.Named("x"), indirect=True),
        ),
        (
            "${x[1]}",
            core.ParameterExpr.Parameter(
                core.Parameter.NamedWithIndex("x", "1"), indirect=False
            ),
        ),
        (
            "${x/a/b}",
            core.ParameterExpr.ReplaceSubstring(
                core.Parameter.Named("x"),
                indirect=False,
                pattern="a",
                replacement="b",
                match_kind=core.SubstringMatchKind.FirstOccurrence,
            ),
        ),
    ],
)
def test_sh_mode_reads_bash_parameter_expansions_as_text(function, text, expr):
    expansion = core.WordPiece.ParameterExpansion(expr)
    assert function(text) == (core.WordPieceWithSource(expansion, 0, len(text)),)
    assert function(text, sh_mode=True) == (text_piece("$", 0), text_piece(text[1:], 1))


def test_heredoc_offsets_are_char_indices_and_tilde_is_text():
    assert core.parse_heredoc(f"~/{E_ACUTE}$x") == (
        text_piece(f"~/{E_ACUTE}", 0),
        core.WordPieceWithSource(named("x"), 3, 5),
    )


@pytest.mark.parametrize("text", ["${x}", "x:-y", "#x", "!x", ""])
def test_parse_parameter_rejects_anything_beyond_the_parameter(text):
    with pytest.raises(core.WordParseError):
        core.parse_parameter(text)


@pytest.mark.parametrize("text", ["x[1]", "x[@]"])
def test_sh_mode_rejects_array_parameters(text):
    with pytest.raises(core.WordParseError):
        core.parse_parameter(text, sh_mode=True)


@pytest.mark.parametrize("text", ["{a", "$", "$x", "x'y'", "a${x"])
def test_word_without_brace_expression_is_a_single_text(text):
    assert core.parse_brace_expansions(text) == (core.BraceExpressionOrText.Text(text),)


@pytest.mark.parametrize(
    "text", ["", "'", "'x", '"', '"{a,b}', "`", "$(x", "$[", "$(cat <<)"]
)
def test_brace_expansions_without_a_leading_piece_is_none(text):
    assert core.parse_brace_expansions(text) is None


@pytest.mark.parametrize("text", ["a'", 'x"', "a`", "a$(", '$"'])
def test_brace_expansions_failing_after_a_parsed_piece_raise(text):
    with pytest.raises(core.WordParseError):
        core.parse_brace_expansions(text)


def test_sh_mode_splits_parameter_expansion_braces():
    text = core.BraceExpressionOrText.Text
    assert core.parse_brace_expansions("${x,,}") == (text("${x,,}"),)
    child = core.BraceExpressionMember.Child
    assert core.parse_brace_expansions("${x,,}", sh_mode=True) == (
        text("$"),
        core.BraceExpressionOrText.Expr(
            (child((text("x"),)), child((text(""),)), child((text(""),)))
        ),
    )


def test_lone_surrogate_is_rejected_at_the_boundary():
    with pytest.raises(UnicodeEncodeError):
        core.parse_word("\udc80")
    with pytest.raises(UnicodeEncodeError):
        core.parse_program("echo \udc80")
