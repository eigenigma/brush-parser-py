"""The installed stubs mirror the compiled module's docstrings."""

import ast
import inspect

from brush_parser import _core as core
from tests._helpers import INSTALLED_STUB_DIR, installed_stubs, variant_classes

PENDING_ROOT: frozenset[str] = frozenset({"_core"})
PENDING_AST_A: frozenset[str] = frozenset(
    {
        "AndOrList",
        "Assignment",
        "AssignmentName",
        "AssignmentName.VariableName",
        "AssignmentValue",
        "AssignmentValue.Scalar",
        "Command",
        "Command.Compound",
        "Command.Function",
        "CommandPrefixOrSuffixItem",
        "CommandPrefixOrSuffixItem.IoRedirect",
        "CommandPrefixOrSuffixItem.ProcessSubstitution",
        "CommandPrefixOrSuffixItem.Word",
        "CompoundList",
        "CompoundListItem",
        "PipelineTimed",
        "ProcessSubstitutionKind",
        "Program",
        "SeparatorOperator",
        "SimpleCommand",
    }
)
PENDING_AST_B: frozenset[str] = frozenset(
    {
        "BinaryPredicate",
        "CaseItemPostAction",
        "CompoundCommand",
        "ExtendedTestExpr",
        "FunctionBody",
        "FunctionDefinition",
        "IoFileRedirectKind",
        "IoFileRedirectTarget",
        "IoFileRedirectTarget.Fd",
        "IoFileRedirectTarget.Filename",
        "IoFileRedirectTarget.ProcessSubstitution",
        "IoRedirect.File",
        "IoRedirect.HereDocument",
        "IoRedirect.HereString",
        "RedirectList",
        "UnaryPredicate",
        "WhileOrUntilClauseCommand",
    }
)
PENDING_WORD: frozenset[str] = frozenset(
    {
        "BraceExpressionMember",
        "BraceExpressionOrText",
        "BraceExpressionOrText.Text",
        "Parameter",
        "Parameter.Named",
        "Parameter.Special",
        "ParameterTestType",
        "SpecialParameter",
        "SubstringMatchKind",
        "TildeExpr",
        "WordPiece",
        "WordPiece.EscapeSequence",
        "WordPiece.ParameterExpansion",
        "WordPiece.TildeExpansion",
    }
)


def cleaned(doc: str | None) -> str | None:
    return inspect.cleandoc(doc) if doc is not None and doc.strip() else None


def runtime_docstrings() -> dict[str, str | None]:
    docs = {"_core": cleaned(core.__doc__)}
    for name in core.__all__:
        member = getattr(core, name)
        if inspect.isclass(member):
            docs[name] = cleaned(member.__doc__)
            for variant in variant_classes(member):
                docs[variant.__qualname__] = cleaned(variant.__doc__)
        elif inspect.isroutine(member):
            docs[name] = cleaned(member.__doc__)
    return docs


def stub_docstrings() -> dict[str, str | None]:
    docs = {}
    for name, text in installed_stubs().items():
        module = ast.parse(text, filename=str(INSTALLED_STUB_DIR / name))
        if name == "_core.pyi":
            docs["_core"] = cleaned(ast.get_docstring(module, clean=False))
        for node in module.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and not (
                node.name.startswith("_")
            ):
                docs[node.name] = cleaned(ast.get_docstring(node, clean=False))
                for variant in node.body:
                    if isinstance(variant, ast.ClassDef):
                        docs[f"{node.name}.{variant.name}"] = cleaned(
                            ast.get_docstring(variant, clean=False)
                        )
    return docs


def test_runtime_docstrings_match_installed_stubs():
    runtime = runtime_docstrings()
    stubs = stub_docstrings()
    assert runtime.keys() == stubs.keys()
    for name, doc in runtime.items():
        assert stubs[name] == doc, name


def test_missing_docstrings_are_tracked_exactly():
    missing = {name for name, doc in runtime_docstrings().items() if doc is None}
    assert missing == PENDING_ROOT | PENDING_AST_A | PENDING_AST_B | PENDING_WORD
