import inspect

import pytest

from brush_parser import _core as core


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
    assert options == {
        "enable_extended_globbing": True,
        "posix_mode": False,
        "sh_mode": False,
        "tilde_expansion_at_word_start": True,
        "tilde_expansion_after_colon": False,
    }


def test_options_reach_the_tokenizer_and_parser():
    core.parse_program("echo @(a|b)")
    with pytest.raises(core.ParseError):
        core.parse_program("echo @(a|b)", enable_extended_globbing=False)
    core.parse_program("a=(1 2)")
    with pytest.raises(core.ParseError):
        core.parse_program("a=(1 2)", sh_mode=True)


def test_lone_surrogate_is_rejected_at_the_boundary():
    with pytest.raises(UnicodeEncodeError):
        core.parse_word("\udc80")
    with pytest.raises(UnicodeEncodeError):
        core.parse_program("echo \udc80")
