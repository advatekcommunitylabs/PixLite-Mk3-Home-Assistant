"""Check the source-tree installation contract and bundled resources."""

import ast
import hashlib
import json
from pathlib import Path
import struct

from awesomeversion import AwesomeVersion

ROOT = Path(__file__).parents[1]
COMPONENT = ROOT / "custom_components/advatek_pixlite"


def test_source_tree_metadata_and_supported_version():
    metadata = json.loads((ROOT / "hacs.json").read_text())
    manifest = json.loads((COMPONENT / "manifest.json").read_text())
    assert metadata["name"] == manifest["name"]
    assert AwesomeVersion(metadata["homeassistant"]) == AwesomeVersion("2026.10.2")
    assert not metadata.get("content_in_root", False)
    assert not metadata.get("zip_release", False)
    assert "filename" not in metadata
    assert manifest["domain"] == COMPONENT.name
    assert list(manifest) == [
        "domain",
        "name",
        *sorted(manifest.keys() - {"domain", "name"}),
    ]
    assert AwesomeVersion(manifest["version"]).valid
    assert manifest["config_flow"] is True
    assert manifest["issue_tracker"].startswith("https://github.com/")
    assert sorted(
        path.name
        for path in COMPONENT.parent.iterdir()
        if path.is_dir() and not path.name.startswith("__")
    ) == [COMPONENT.name]


def test_all_platforms_and_vendored_transport_are_in_installable_folder():
    constants = ast.parse((COMPONENT / "const.py").read_text())
    platforms = next(
        ast.literal_eval(node.value)
        for node in constants.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "PLATFORMS"
            for target in node.targets
        )
    )
    assert set(platforms) == {
        "sensor",
        "binary_sensor",
        "select",
        "button",
        "light",
        "number",
        "media_player",
    }
    for name in platforms:
        assert (COMPONENT / f"{name}.py").is_file()
    for name in (
        "__init__.py",
        "config_flow.py",
        "_client/__init__.py",
        "_client/_tls.py",
        "_client/_root.py",
    ):
        assert (COMPONENT / name).is_file()


def test_complete_english_translation_is_shipped():
    assert json.loads((COMPONENT / "translations/en.json").read_text()) == json.loads(
        (COMPONENT / "strings.json").read_text()
    )


def test_brand_images_match_reviewed_sources_and_png_dimensions():
    outputs = json.loads((ROOT / "docs/branding-provenance.json").read_text())[
        "outputs"
    ]
    assert set(outputs) == {
        f"{theme}{name}{scale}.png"
        for theme in ("", "dark_")
        for name in ("icon", "logo")
        for scale in ("", "@2x")
    }
    for name, metadata in outputs.items():
        data = (COMPONENT / "brand" / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == metadata["sha256"]
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", data[16:24]) == (
            metadata["width"],
            metadata["height"],
        )
