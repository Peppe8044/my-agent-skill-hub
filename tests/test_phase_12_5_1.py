import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import hub
from scripts import project_install as pi
from scripts.bootstrap import launch, update
from tests.support import Isolated, TEST_REVISION, clean_hub


class HardeningTests(Isolated, unittest.TestCase):
    def setUp(self):
        super().setUp()
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.target = Path(project.name)

    def snapshot(self):
        return {p.relative_to(self.target).as_posix(): p.read_bytes()
                for p in self.target.rglob("*") if p.is_file()
                and ".agent-hub/backups/" not in p.relative_to(self.target).as_posix()}

    def test_checkout_provenance_uses_git_and_distinguishes_modified(self):
        def probe(status=b"", ignored=b"", index=b"H AGENTS.md\0", top=None):
            responses = [os.fsencode(top or self.target) + b"\n", b"a" * 40 + b"\n",
                         status, ignored, index]
            with patch.dict(os.environ, {"GIT_DIR": "fixture"}), patch(
                "scripts.project_install.subprocess.run",
                side_effect=[subprocess.CompletedProcess([], 0, stdout=value) for value in responses],
            ) as git:
                result = pi.hub_revision(self.target)
            self.assertNotIn("GIT_DIR", git.call_args.kwargs["env"])
            self.assertEqual("0", git.call_args.kwargs["env"]["GIT_OPTIONAL_LOCKS"])
            return result

        self.assertEqual(TEST_REVISION, probe())
        for arguments in ({"status": b" M AGENTS.md\0"}, {"ignored": b"skills/local/SKILL.md"},
                          {"index": b"S AGENTS.md\0"}):
            self.assertEqual({**TEST_REVISION, "state": "modified"}, probe(**arguments))
        self.assertEqual({"commit": None, "state": "unverified"}, probe(top=self.target.parent))

    @clean_hub
    def test_mismatched_and_modified_checkout_leave_project_untouched(self):
        pi.install(hub.ROOT, self.target)
        before = self.snapshot()
        revised = {**TEST_REVISION, "commit": "b" * 40}
        for revision in (revised, {**TEST_REVISION, "state": "modified"}):
            with patch("scripts.bootstrap.hub_revision", return_value=revision), patch(
                "scripts.bootstrap.subprocess.call"
            ) as client:
                with self.assertRaisesRegex(ValueError, "explicit update|clean"):
                    launch(self.target, {})
                client.assert_not_called()
            self.assertEqual(before, self.snapshot())
        with patch("scripts.project_install.hub_revision", return_value=revised):
            update(hub.ROOT, self.target)
        self.assertEqual(revised, json.loads((self.target / pi.MANIFEST).read_bytes())["hub_revision"])

    @clean_hub
    def test_launch_requires_both_tracker_events(self):
        pi.install(hub.ROOT, self.target)
        path = self.target / ".claude/settings.json"
        settings = json.loads(path.read_bytes())
        group = settings["hooks"]["SubagentStop"][0]
        group["hooks"][0]["type"] = "prompt"
        path.write_text(json.dumps(settings), encoding="utf-8")
        with patch("scripts.bootstrap.subprocess.call") as client:
            with self.assertRaisesRegex(ValueError, "usage_tracker"):
                launch(self.target, {})
            client.assert_not_called()

    @clean_hub
    def test_write_failure_restores_original_bytes_and_allows_retry(self):
        pi.install(hub.ROOT, self.target)
        before = self.snapshot()
        original_write = pi.write_value

        def fail_manifest_once(path, value):
            if path.name == "manifest.json" and value != before[pi.MANIFEST]:
                path.write_bytes(b"partial")
                raise OSError("fixture write failed")
            original_write(path, value)

        changed_settings = json.loads(before[".claude/settings.json"])
        changed_settings["permissions"] = {"allow": ["Bash(ls)"]}
        with patch("scripts.project_install.write_value", side_effect=fail_manifest_once), patch(
            "scripts.project_install.hm.finalize_settings", return_value=json.dumps(changed_settings).encode()
        ):
            with self.assertRaisesRegex(OSError, "fixture write failed"):
                update(hub.ROOT, self.target, mcp_profile="development")
        self.assertEqual(before, self.snapshot())
        self.assertEqual("development", update(
            hub.ROOT, self.target, mcp_profile="development")["installation"]["mcp"]["profile"])

    @clean_hub
    def test_failed_recovery_blocks_launch(self):
        pi.install(hub.ROOT, self.target)
        original_write = pi.write_value
        manifest = pi.checked_path(self.target, pi.MANIFEST)

        def fail_manifest(path, value):
            if path == manifest:
                raise OSError("fixture write failed")
            original_write(path, value)

        with patch("scripts.project_install.write_value", side_effect=fail_manifest):
            with self.assertRaisesRegex(ValueError, "Recovery failed"):
                update(hub.ROOT, self.target, mcp_profile="development")
        self.assertTrue((self.target / pi.PENDING).exists())
        with patch("scripts.bootstrap.subprocess.call") as client:
            with self.assertRaisesRegex(ValueError, "operator recovery"):
                launch(self.target, {})
            client.assert_not_called()

    @clean_hub
    def test_rollback_preflights_late_invalid_path_and_changed_manifest(self):
        pi.install(hub.ROOT, self.target)
        backup = update(hub.ROOT, self.target, mcp_profile="development")["installation"]["backup"]
        folder = self.target / pi.BACKUPS / backup
        meta_path = folder / "meta.json"
        original = meta_path.read_bytes()
        meta = json.loads(original)
        meta["files"][".claude/hooks/../../outside"] = {"before": None, "after": None}
        meta_path.write_text(json.dumps(meta), encoding="utf-8")
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "Unsafe path"):
            pi.rollback(self.target, backup)
        self.assertEqual(before, self.snapshot())
        meta_path.write_bytes(original)
        manifest = self.target / pi.MANIFEST
        manifest.write_bytes(manifest.read_bytes() + b" ")
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "Manifest changed"):
            pi.rollback(self.target, backup)
        self.assertEqual(before, self.snapshot())

    @clean_hub
    def test_rollback_rejects_linked_backup_source(self):
        pi.install(hub.ROOT, self.target)
        backup = update(hub.ROOT, self.target, mcp_profile="development")["installation"]["backup"]
        saved = self.target / pi.BACKUPS / backup / "files" / pi.MANIFEST
        other = self.target / "original-backup.json"
        saved.replace(other)
        try:
            os.link(other, saved)
        except OSError as exc:
            self.skipTest(f"hard links unavailable: {exc.winerror if os.name == 'nt' else exc.errno}")
        with self.assertRaisesRegex(ValueError, "Unsafe path"):
            pi.rollback(self.target, backup)

    def test_path_validation_rejects_windows_junction(self):
        if os.name != "nt":
            self.skipTest("Windows junction test")
        actual = self.target / "actual"
        actual.mkdir()
        junction = self.target / "junction"
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(actual)],
                       capture_output=True, check=True)
        self.addCleanup(junction.rmdir)
        with self.assertRaisesRegex(ValueError, "Unsafe path"):
            pi.checked_path(self.target, "junction/settings.json")
