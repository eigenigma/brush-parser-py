"""The package re-exports the compiled module's public surface."""

import tomllib
from pathlib import Path

import brush_parser
from brush_parser import _core as core
from tests._helpers import exported_classes, variant_classes


def public_names(module: object) -> set[str]:
    return {name for name in dir(module) if not name.startswith("_")}


def test_core_exports_exactly_the_registered_names():
    assert public_names(core) == set(core.__all__)


def test_package_reexports_everything():
    assert public_names(brush_parser) >= public_names(core)
    assert set(brush_parser.__all__) == public_names(core)


def test_every_class_reports_the_core_module():
    for cls in exported_classes():
        assert cls.__module__ == "brush_parser._core", cls


def test_variant_classes_report_the_core_module():
    for cls in exported_classes():
        for variant in variant_classes(cls):
            assert variant.__module__ == "brush_parser._core", variant


def test_version_constant():
    manifest = Path(__file__).resolve().parent.parent / "Cargo.toml"
    with manifest.open("rb") as file:
        dependencies = tomllib.load(file)["dependencies"]
    assert dependencies["brush-parser"] == f"={core.BRUSH_PARSER_VERSION}"
