"""Verify and test a retained client source distribution without hardware access."""

import argparse
from email.parser import BytesParser
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import sys
import tarfile
import tomllib

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Check metadata and source bytes, then run the archive's own protocol tests."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    archive = args.archive.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    prefix = f"advatek_pixlite_client-{project['version']}"
    with tarfile.open(archive) as source:
        names = set()
        for member in source.getmembers():
            destination = (output / member.name).resolve()
            if (
                not destination.is_relative_to(output)
                or not (member.isfile() or member.isdir())
                or Path(member.name).parts[0] != prefix
                or member.name in names
                or "\\" in member.name
            ):
                raise ValueError("Unsafe or unexpected source archive member")
            names.add(member.name)
        source.extractall(output, filter="data")
    extracted = output / prefix
    client = "custom_components/advatek_pixlite/_client"
    expected = [
        "LICENSE",
        "NOTICE",
        "docs/client.md",
        "docs/https.md",
        "pyproject.toml",
    ]
    expected.extend(
        str(path.relative_to(ROOT))
        for path in (ROOT / client).glob("*")
        if path.is_file()
    )
    for name in expected:
        if (extracted / name).read_bytes() != (ROOT / name).read_bytes():
            raise ValueError(f"Archive source differs from the reviewed source: {name}")
    metadata = BytesParser().parsebytes((extracted / "PKG-INFO").read_bytes())
    if (
        metadata["Name"] != project["name"]
        or metadata["Version"] != project["version"]
        or metadata["License-Expression"] != "Apache-2.0"
        or metadata["Requires-Python"] != project["requires-python"]
        or {Requirement(value) for value in metadata.get_all("Requires-Dist", [])}
        != {Requirement(value) for value in project["dependencies"]}
        or sorted(metadata.get_all("License-File", [])) != ["LICENSE", "NOTICE"]
    ):
        raise ValueError("Client distribution metadata differs from pyproject.toml")
    plugin = output / "retained_client_fixtures.py"
    plugin.write_text(
        "from pathlib import Path\nimport hashlib\nimport pytest\n"
        "@pytest.fixture\ndef tmp_path(request):\n"
        f"    root = Path({str(output / 'fixtures')!r})\n"
        "    path = root / hashlib.sha256(request.node.nodeid.encode()).hexdigest()[:20]\n"
        "    path.mkdir(parents=True, exist_ok=False)\n    return path\n"
    )
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(output), str(extracted)]
    os.chdir(extracted)

    def audit(event: str, arguments: tuple) -> None:
        """Keep all files and prohibit child processes, UDP and non-loopback traffic."""
        if event in {
            "os.remove",
            "os.rmdir",
            "shutil.rmtree",
            "subprocess.Popen",
            "os.system",
            "socket.sendto",
            "socket.sendmsg",
        }:
            raise RuntimeError(f"Operation prohibited during package tests: {event}")
        if event in {"socket.connect", "socket.bind", "socket.getaddrinfo"}:
            host = arguments[0] if event == "socket.getaddrinfo" else arguments[1][0]
            if host != "localhost" and not ipaddress.ip_address(host).is_loopback:
                raise RuntimeError("Only loopback TCP is permitted")

    sys.addaudithook(audit)
    import pytest

    result = pytest.main(
        [
            "-p",
            "pytest_asyncio.plugin",
            "-p",
            "retained_client_fixtures",
            "-p",
            "no:cacheprovider",
            "--capture=sys",
            "--tb=short",
            "-q",
            f"--junitxml={output / 'junit.xml'}",
            "tests/test_api.py",
            "tests/test_tls.py",
            "tests/test_advatek_tls.py",
        ]
    )
    modules = [
        module
        for name, module in sys.modules.items()
        if name in {"pixlite_api", "pixlite_tls_api", "vendor_tls_api"}
    ]
    origin_ok = len(modules) == 3 and all(
        Path(module.__file__).resolve().is_relative_to(extracted) for module in modules
    )
    no_ha = "homeassistant" not in sys.modules
    passed = result == 0 and origin_ok and no_ha
    (output / "result.json").write_text(
        json.dumps(
            {
                "passed": passed,
                "pytest_exit_code": int(result),
                "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "metadata_and_source_match": True,
                "client_loaded_from_archive": origin_ok,
                "homeassistant_not_imported": no_ha,
                "private_upload_block": "Private :: Do Not Upload"
                in metadata.get_all("Classifier", []),
            },
            indent=2,
        )
    )
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
