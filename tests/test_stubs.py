"""The installed stubs describe the compiled module."""

import ast
import os
import subprocess
import sys

from brush_parser import _core as core
from tests._helpers import INSTALLED_STUB_DIR, installed_stubs

MODULE = core.__name__


def run_stubtest(stub_path=None):
    env = os.environ.copy()
    if stub_path is None:
        env.pop("MYPYPATH", None)
    else:
        env["MYPYPATH"] = str(stub_path)
    return subprocess.run(
        [sys.executable, "-m", "mypy.stubtest", MODULE],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )


def write_stub_overlay(root, stubs):
    # MYPYPATH selects these stubs; Python still imports the installed extension.
    package = root / INSTALLED_STUB_DIR.name
    package.mkdir()
    (package / "__init__.pyi").touch()
    for name, text in stubs.items():
        (package / name).write_text(text)


def merge_stubs(stubs):
    """Move definitions into _core so stubtest does not skip re-exported classes."""
    imports = set()
    bodies = []
    for text in stubs.values():
        lines = text.splitlines(keepends=True)
        for node in reversed(ast.parse(text).body):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                start, end = node.lineno - 1, node.end_lineno
                if isinstance(node, ast.Import) or node.level == 0:
                    imports.add("".join(lines[start:end]))
                del lines[start:end]
        bodies.append("".join(lines).strip())
    return "".join(sorted(imports)) + "\n\n".join(bodies) + "\n"


def run_merged_stubtest(root, stubs):
    write_stub_overlay(root, {"_core.pyi": merge_stubs(stubs)})
    return run_stubtest(root)


def assert_only_error(completed, qualified_name):
    output = completed.stdout + completed.stderr
    assert completed.returncode == 1, output
    assert [
        line.split(maxsplit=2)[1]
        for line in output.splitlines()
        if line.startswith("error: ")
    ] == [qualified_name], output


def test_installed_core_stub_matches_runtime():
    completed = run_stubtest()
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_installed_core_stub_check_detects_dropped_export(tmp_path):
    stubs = installed_stubs()
    export = '    "BRUSH_PARSER_VERSION",\n'
    assert stubs["_core.pyi"].count(export) == 1
    stubs["_core.pyi"] = stubs["_core.pyi"].replace(export, "")
    write_stub_overlay(tmp_path, stubs)

    completed = run_stubtest(tmp_path)
    assert_only_error(completed, f"{MODULE}.__all__")
    assert "Names exported in the stub but not at runtime: []" in completed.stdout
    assert (
        "Names exported at runtime but not in the stub: ['BRUSH_PARSER_VERSION']"
        in completed.stdout
    )


def test_merged_stub_matches_runtime_classes(tmp_path):
    completed = run_merged_stubtest(tmp_path, installed_stubs())
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_merged_stub_check_detects_wrong_leaf_constructor(tmp_path):
    stubs = installed_stubs()
    parameter = "__new__(cls, value: str, loc: SourceSpan | None)"
    assert stubs["_ast_words.pyi"].count(parameter) == 1
    stubs["_ast_words.pyi"] = stubs["_ast_words.pyi"].replace(
        parameter, "__new__(cls, text: str, loc: SourceSpan | None)"
    )
    completed = run_merged_stubtest(tmp_path, stubs)
    assert_only_error(completed, f"{MODULE}.Word.__new__")


def test_every_stub_stays_navigable():
    for name, text in installed_stubs().items():
        lines = text.count("\n")
        assert lines < 400, f"{name} has {lines} lines"
