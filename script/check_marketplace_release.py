"""Check a proposed Marketplace release's local Git objects before publication."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = "custom_components/advatek_pixlite"
PAYLOAD = ("hacs.json", COMPONENT)


def git(repo: Path, *args: str) -> str:
    """Read Git data without modifying the working tree."""
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True, stderr=subprocess.PIPE
    ).strip()


def commit(repo: Path, value: str) -> str:
    """Reject mutable refs; compare specific reviewed and proposed commits."""
    if not re.fullmatch(r"[0-9a-fA-F]{40}", value):
        raise ValueError("Supply a full commit SHA, not a branch or tag name.")
    return git(repo, "rev-parse", "--verify", f"{value}^{{commit}}")


def check_release(repo: Path, reviewed: str, target: str, tag: str) -> str:
    """Check version and all installer payload paths against the reviewed tree."""
    reviewed = commit(repo, reviewed)
    target = commit(repo, target)
    metadata = json.loads(git(repo, "show", f"{target}:hacs.json"))
    manifest = json.loads(git(repo, "show", f"{target}:{COMPONENT}/manifest.json"))
    if not isinstance(metadata, dict) or not isinstance(manifest, dict):
        raise ValueError("Root metadata and integration manifest must be JSON objects.")
    if manifest.get("domain") != "advatek_pixlite":
        raise ValueError("The target manifest has the wrong domain.")
    if not metadata.get("name") or metadata["name"] != manifest.get("name"):
        raise ValueError("The root metadata and manifest names do not match.")
    version = manifest.get("version")
    if not isinstance(version, str) or not version or tag not in (version, f"v{version}"):
        raise ValueError(f"Release tag {tag!r} does not match manifest version {version!r}.")
    if metadata.get("content_in_root") or metadata.get("zip_release") or "filename" in metadata:
        raise ValueError("The target does not describe the reviewed source-tree installation.")
    changes = git(repo, "diff", "--name-only", reviewed, target, "--", *PAYLOAD)
    if changes:
        raise ValueError(f"Target installer payload differs from reviewed payload:\n{changes}")
    count = len(git(repo, "ls-tree", "-r", "--name-only", target, "--", COMPONENT).splitlines())
    return (
        f"PASS: {tag} ({version}); {count} component files and root hacs.json match.\n"
        f"Reviewed commit: {reviewed}\nTarget commit:   {target}\n"
        "Local payload check only; release notes, approval and native installation remain separate."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed", required=True, help="Full approved payload commit SHA")
    parser.add_argument("--target", required=True, help="Full proposed release target commit SHA")
    parser.add_argument("--tag", required=True, help="Proposed GitHub release tag")
    args = parser.parse_args()
    try:
        print(check_release(ROOT, args.reviewed, args.target, args.tag))
    except (ValueError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr.strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"FAIL: {detail}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
