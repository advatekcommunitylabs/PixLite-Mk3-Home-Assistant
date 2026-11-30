"""Run the exported sensor integration through Home Assistant's custom loader."""

import argparse
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import shutil
import sys

from prepare_core import ROOT, prepare


def main() -> None:
    """Retain an isolated export and test it without non-loopback traffic or deletion."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    source_files = [ROOT / "pyproject.toml"]
    for directory in (
        "core",
        "custom_components",
        "script",
        "tests/components",
        "docs/upstream",
        "branding",
    ):
        source_files.extend(
            path
            for path in (ROOT / directory).rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        )

    def source_hashes() -> dict[str, str]:
        """Bind the export and tests to the source files consumed by this run."""
        return {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(source_files)
        }

    before = source_hashes()
    (root / "source-hashes.json").write_text(json.dumps(before, indent=2))
    exported = root / "export"
    prepare(exported, "0.1.0", draft=True)
    component = root / "custom_components/advatek_pixlite"
    shutil.copytree(exported / "homeassistant/components/advatek_pixlite", component)
    shutil.copytree(
        ROOT / "custom_components/advatek_pixlite/_client",
        root / "advatek_pixlite_client",
    )
    manifest_path = component / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest.update(version="0.0.0", requirements=[], quality_scale="custom")
    manifest_path.write_text(json.dumps(manifest))
    (component / "translations").mkdir()
    shutil.copyfile(component / "strings.json", component / "translations/en.json")
    tests = root / "tests/components/advatek_pixlite"
    tests.mkdir(parents=True)
    shutil.copyfile(ROOT / "tests/components/conftest.py", tests.parent / "conftest.py")
    for source in (exported / "tests/components/advatek_pixlite").glob("*.py"):
        text = (
            source.read_text()
            .replace(
                "homeassistant.components.advatek_pixlite",
                "custom_components.advatek_pixlite",
            )
            .replace(
                "from tests.common import",
                "from pytest_homeassistant_custom_component.common import",
            )
        )
        (tests / source.name).write_text(text)
    shutil.copyfile(ROOT / "pyproject.toml", root / "pyproject.toml")
    os.environ["PIXLITE_CORE_TEST_OUTPUT"] = str(root)
    os.environ["COVERAGE_FILE"] = str(root / ".coverage")
    if args.windows:
        os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    sys.path.insert(0, str(root))
    os.chdir(root)
    sys.dont_write_bytecode = True

    def audit(event: str, arguments: tuple) -> None:
        """Restrict the test process to retained files and loopback TCP."""
        if event in {
            "os.remove",
            "os.rmdir",
            "shutil.rmtree",
            "subprocess.Popen",
            "os.system",
            "socket.sendto",
            "socket.sendmsg",
        }:
            raise RuntimeError(f"Operation prohibited during offline tests: {event}")
        if event in {"socket.connect", "socket.bind", "socket.getaddrinfo"}:
            host = arguments[0] if event == "socket.getaddrinfo" else arguments[1][0]
            if host != "localhost" and not ipaddress.ip_address(host).is_loopback:
                raise RuntimeError("Only loopback TCP is permitted")

    sys.addaudithook(audit)
    from coverage import Coverage
    import pytest

    import homeassistant  # noqa: F401  Establish the validation-library compatibility alias.

    coverage = Coverage(data_file=None, branch=True, source=[str(component)])
    coverage.start()
    plugins = (
        [
            "-p",
            "pytest_asyncio.plugin",
            "-p",
            "core_test_fixtures",
        ]
        if args.windows
        else []
    )
    result = pytest.main(
        [
            *plugins,
            "-p",
            "no:cacheprovider",
            "--capture=sys",
            "--tb=short",
            f"--junitxml={root / 'junit.xml'}",
            "-q",
            "tests",
        ]
    )
    coverage.stop()
    coverage.json_report(outfile=str(root / "coverage.json"))
    measured = json.loads((root / "coverage.json").read_text())
    flow = next(
        value["summary"]
        for name, value in measured["files"].items()
        if Path(name).name == "config_flow.py"
    )
    flow_complete = flow["missing_lines"] == 0 and flow["missing_branches"] == 0
    unchanged = source_hashes() == before
    passed = result == 0 and flow_complete and unchanged
    (root / "result.json").write_text(
        json.dumps(
            {
                "passed": passed,
                "pytest_exit_code": int(result),
                "windows_fixtures": args.windows,
                "config_flow_full_coverage": flow_complete,
                "source_unchanged": unchanged,
            },
            indent=2,
        )
    )
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
