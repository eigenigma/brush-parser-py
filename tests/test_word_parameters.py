import pytest

from brush_parser import _core as core
from tests._helpers import expansion

X = core.Parameter.Named("x")
Sourced = core.WordPieceWithSource
Text = core.WordPiece.Text


def special(parameter: core.SpecialParameter) -> core.Parameter:
    return core.Parameter.Special(parameter)


def direct(parameter: core.Parameter) -> core.WordPiece:
    return core.WordPiece.ParameterExpansion(
        core.ParameterExpr.Parameter(parameter, indirect=False)
    )


UNBRACED_REFERENCES = {
    "1": core.Parameter.Positional(1),
    "0": special(core.SpecialParameter.ShellName()),
    "?": special(core.SpecialParameter.LastExitStatus()),
    "@": special(core.SpecialParameter.AllPositionalParameters(concatenate=False)),
    "*": special(core.SpecialParameter.AllPositionalParameters(concatenate=True)),
    "#": special(core.SpecialParameter.PositionalParameterCount()),
    "-": special(core.SpecialParameter.CurrentOptionFlags()),
    "$": special(core.SpecialParameter.ProcessId()),
    "!": special(core.SpecialParameter.LastBackgroundProcessId()),
    "x": X,
}

REFERENCES = {
    **UNBRACED_REFERENCES,
    "10": core.Parameter.Positional(10),
    "4294967295": core.Parameter.Positional(4294967295),
    "x[1]": core.Parameter.NamedWithIndex("x", "1"),
    "x[$i+1]": core.Parameter.NamedWithIndex("x", "$i+1"),
    "x[@]": core.Parameter.NamedWithAllIndices("x", concatenate=False),
    "x[*]": core.Parameter.NamedWithAllIndices("x", concatenate=True),
}

TRANSFORMS = {
    "u": core.ParameterTransformOp.CapitalizeInitial(),
    "E": core.ParameterTransformOp.ExpandEscapeSequences(),
    "K": core.ParameterTransformOp.PossiblyQuoteWithArraysExpanded(
        separate_words=False
    ),
    "k": core.ParameterTransformOp.PossiblyQuoteWithArraysExpanded(separate_words=True),
    "P": core.ParameterTransformOp.PromptExpand(),
    "Q": core.ParameterTransformOp.Quoted(),
    "A": core.ParameterTransformOp.ToAssignmentLogic(),
    "a": core.ParameterTransformOp.ToAttributeFlags(),
    "L": core.ParameterTransformOp.ToLowerCase(),
    "U": core.ParameterTransformOp.ToUpperCase(),
}


@pytest.mark.parametrize(("reference", "parameter"), REFERENCES.items())
def test_parse_parameter_takes_the_reference_text(reference, parameter):
    assert core.parse_parameter(reference) == parameter


@pytest.mark.parametrize(
    ("reference", "parameter"),
    [
        (reference, parameter)
        for reference, parameter in REFERENCES.items()
        if reference != "!"
    ],
)
def test_braced_parameter(reference, parameter):
    text = f"${{{reference}}}"
    assert core.parse_word(text) == (Sourced(direct(parameter), 0, len(text)),)


@pytest.mark.parametrize(("reference", "parameter"), UNBRACED_REFERENCES.items())
def test_unbraced_parameter(reference, parameter):
    text = f"${reference}"
    assert core.parse_word(text) == (Sourced(direct(parameter), 0, len(text)),)


def test_unbraced_positional_takes_one_digit():
    assert core.parse_word("$10") == (
        Sourced(direct(core.Parameter.Positional(1)), 0, 2),
        Sourced(Text("0"), 2, 3),
    )


def test_unbraced_name_takes_no_subscript():
    assert core.parse_word("$x[1]") == (
        Sourced(direct(X), 0, 2),
        Sourced(Text("[1]"), 2, 5),
    )


def test_sh_mode_subscript_with_an_expansion_inside():
    assert core.parse_word("${x[$i+1]}", sh_mode=True) == (
        Sourced(Text("$"), 0, 1),
        Sourced(Text("{x["), 1, 4),
        Sourced(direct(core.Parameter.Named("i")), 4, 6),
        Sourced(Text("+1]}"), 6, 10),
    )


def test_parsed_special_parameter_is_its_variant_class():
    match expansion("$?"):
        case core.ParameterExpr.Parameter(
            parameter=core.Parameter.Special(
                parameter=core.SpecialParameter.LastExitStatus()
            )
        ):
            pass
        case _:
            pytest.fail("expected $? as SpecialParameter.LastExitStatus")


@pytest.mark.parametrize(("letter", "op"), TRANSFORMS.items())
def test_transform_operators(letter, op):
    assert expansion(f"${{x@{letter}}}") == core.ParameterExpr.Transform(
        X, indirect=False, op=op
    )
