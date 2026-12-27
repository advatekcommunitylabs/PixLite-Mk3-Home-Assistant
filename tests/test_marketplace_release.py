"""Exercise the manual release gate without Home Assistant or network access."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from script.check_marketplace_release import COMPONENT, check_release


class MarketplaceReleaseTest(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.repo = Path(self.workspace.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Release test")
        self.git("config", "user.email", "release-test@example.invalid")
        (self.repo / COMPONENT).mkdir(parents=True)
        self.write("hacs.json", {"name": "PixLite", "homeassistant": "2026.10.2"})
        self.write(
            f"{COMPONENT}/manifest.json",
            {"name": "PixLite", "domain": "advatek_pixlite", "version": "0.4.2-beta.1"},
        )
        (self.repo / COMPONENT / "__init__.py").write_text(
            "VALUE = 1\n", encoding="utf-8"
        )
        self.reviewed = self.save("Approved payload")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.repo), *args], text=True, stderr=subprocess.PIPE
        ).strip()

    def write(self, path, value):
        (self.repo / path).write_text(json.dumps(value), encoding="utf-8")

    def save(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def check(self, target, tag="v0.4.2-beta.1"):
        return check_release(self.repo, self.reviewed, target, tag)

    def test_reviewed_payload_passes(self):
        self.assertIn("PASS", self.check(self.reviewed))

    def test_docs_only_commit_passes(self):
        (self.repo / "README.md").write_text("Review notes\n", encoding="utf-8")
        self.assertIn("PASS", self.check(self.save("Docs only")))

    def test_same_version_different_payload_fails(self):
        (self.repo / COMPONENT / "__init__.py").write_text(
            "VALUE = 2\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "payload differs"):
            self.check(self.save("Different runtime"))

    def test_root_metadata_change_fails(self):
        self.write("hacs.json", {"name": "PixLite", "homeassistant": "2026.11.0"})
        with self.assertRaisesRegex(ValueError, "payload differs"):
            self.check(self.save("Metadata changed"))

    def test_tag_mismatch_fails(self):
        with self.assertRaisesRegex(ValueError, "does not match manifest version"):
            self.check(self.reviewed, tag="v0.4.1-beta.1")

    def test_mutable_target_fails(self):
        with self.assertRaisesRegex(ValueError, "full commit SHA"):
            self.check("HEAD")

    def test_payload_file_removed_fails(self):
        (self.repo / COMPONENT / "__init__.py").unlink()
        with self.assertRaisesRegex(ValueError, "payload differs"):
            self.check(self.save("Incomplete payload"))

    def test_zip_metadata_fails(self):
        self.write(
            "hacs.json",
            {"name": "PixLite", "zip_release": True, "filename": "pixlite.zip"},
        )
        with self.assertRaisesRegex(ValueError, "source-tree installation"):
            self.check(self.save("Unexpected ZIP"))

    def test_wrong_domain_fails(self):
        self.write(
            f"{COMPONENT}/manifest.json",
            {"name": "PixLite", "domain": "unknown", "version": "0.4.2-beta.1"},
        )
        with self.assertRaisesRegex(ValueError, "wrong domain"):
            self.check(self.save("Wrong integration domain"))
