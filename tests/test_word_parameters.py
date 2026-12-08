import pytest

from brush_parser import _core as core
from tests._helpers import expansion

X = core.Parameter.Named("x")

PARAMETERS = {
    "$1": core.Parameter.Positional(1),
    "$?": core.Parameter.Special(core.SpecialParameter.LastExitStatus()),
    "$@": core.Parameter.Special(
        core.SpecialParameter.AllPositionalParameters(concatenate=False)
    ),
    "$*": core.Parameter.Special(
        core.SpecialParameter.AllPositionalParameters(concatenate=True)
    ),
    "$#": core.Parameter.Special(core.SpecialParameter.PositionalParameterCount()),
    "$-": core.Parameter.Special(core.SpecialParameter.CurrentOptionFlags()),
    "$$": core.Parameter.Special(core.SpecialParameter.ProcessId()),
    "$!": core.Parameter.Special(core.SpecialParameter.LastBackgroundProcessId()),
    "$0": core.Parameter.Special(core.SpecialParameter.ShellName()),
    "$x": X,
    "${x[1]}": core.Parameter.NamedWithIndex("x", "1"),
    "${x[@]}": core.Parameter.NamedWithAllIndices("x", concatenate=False),
    "${x[*]}": core.Parameter.NamedWithAllIndices("x", concatenate=True),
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


@pytest.mark.parametrize(("text", "parameter"), PARAMETERS.items())
def test_parameter_forms(text, parameter):
    assert expansion(text) == core.ParameterExpr.Parameter(parameter, indirect=False)


@pytest.mark.parametrize(("letter", "op"), TRANSFORMS.items())
def test_transform_operators(letter, op):
    assert expansion(f"${{x@{letter}}}") == core.ParameterExpr.Transform(
        X, indirect=False, op=op
    )


def test_parse_parameter_takes_the_reference_text():
    assert core.parse_parameter("x") == X
    assert core.parse_parameter("x[1]") == core.Parameter.NamedWithIndex("x", "1")
    assert core.parse_parameter("@") == core.Parameter.Special(
        core.SpecialParameter.AllPositionalParameters(concatenate=False)
    )
    assert core.parse_parameter("3") == core.Parameter.Positional(3)
