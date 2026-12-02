import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import hub
from scripts.bootstrap import bootstrap, launch, update
from scripts.delegation import REAL_LAUNCH_APPROVED
from scripts.mcp_profiles import codex_flags, launch_claude, selected_servers
from tests.support import Isolated, clean_hub


class McpProfilesTests(Isolated, unittest.TestCase):
    def test_profiles_and_claude_project_override(self):
        expected = {"minimal": [], "development": ["technical_docs"],
                    "github": ["technical_docs", "github"], "management": ["clickup"],
                    "gamedev": ["technical_docs"], "full": ["technical_docs", "github", "clickup"]}
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            github = selected_servers(hub.ROOT, "github")["github"]
            custom = {**github, "headers": {"Authorization": "${FIXTURE_TOKEN}"}}
            original = json.dumps({"mcpServers": {"alias": custom, "other": {"command": "fixture"}}})
            path = target / ".mcp.json"
            path.write_text(original, encoding="utf-8")

            def capture(cmd, **kwargs):
                active = json.loads(Path(cmd[-1]).read_text(encoding="utf-8"))["mcpServers"]
                self.assertEqual(expected[profile], list(active))
                self.assertEqual("false", kwargs["env"]["ENABLE_CLAUDEAI_MCP_SERVERS"])
                if "github" in active:
                    self.assertEqual(custom, active["github"])
                return 0

            with patch("scripts.mcp_profiles.subprocess.call", side_effect=capture) as call:
                for profile in expected:
                    launch_claude(["fixture"], target, {}, selected_servers(hub.ROOT, profile))
            self.assertFalse(Path(call.call_args.args[0][-1]).exists())
            self.assertEqual(original, path.read_text(encoding="utf-8"))

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, hub.main(list(args)))

    def manifest(self, target):
        return json.loads((target / ".agent-hub/manifest.json").read_text(encoding="utf-8"))

    @patch("scripts.bootstrap.probe_memory")
    @patch("scripts.project_install.subprocess.run")
    @clean_hub
    def test_cli_defaults_and_explicit_profiles(self, git, probe):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            self.cli("new", "--name", "game", "--kind", "godot", "--directory", folder)
            self.cli("install", "--target", str(base / "installed"))
            self.cli("bootstrap", "--target", str(base / "bootstrapped"))
            for target in (base / "game", base / "installed", base / "bootstrapped"):
                result = self.manifest(target)
                self.assertEqual(("core", "minimal"), (result["profile"], result["mcp_profile"]))
                self.assertFalse((target / ".mcp.json").exists())
                self.assertEqual(30, len(list(target.glob(".claude/agents/*.md"))))
                for runtime in (".agents", ".claude"):
                    self.assertEqual(43, len(list(target.glob(f"{runtime}/skills/*/SKILL.md"))))
            self.assertTrue((base / "game/tools/pixel-art/sprites.py").is_file())
            self.cli("new", "--name", "full", "--kind", "godot", "--directory", folder,
                     "--profile", "full", "--mcp-profile", "development")
            self.assertFalse(any("submodule" in c.args[0] for c in git.call_args_list))
            probe.assert_not_called()
            self.cli("bootstrap", "--target", str(base / "full"))
            self.cli("install", "--target", str(base / "full"), "--no-fetch")
            self.cli("update", "--target", str(base / "full"))
            self.assertFalse(any("submodule" in c.args[0] for c in git.call_args_list))
            full = self.manifest(base / "full")
            self.assertEqual(("full", "development"), (full["profile"], full["mcp_profile"]))
            self.cli("install", "--target", str(base / "fetched"), "--profile", "full", "--fetch")
            fetches = [c.args[0] for c in git.call_args_list if "submodule" in c.args[0]]
            self.assertEqual([["git", "-C", str(hub.ROOT), "submodule", "update", "--init"]], fetches)
            self.assertFalse(REAL_LAUNCH_APPROVED)

    @patch("scripts.bootstrap.codex_flags", return_value=[])
    @patch("scripts.bootstrap.shutil.which", return_value="codex")
    @patch("scripts.bootstrap.subprocess.call", return_value=0)
    @clean_hub
    def test_launch_overrides_and_legacy_manifests(self, client, which, flags):
        with tempfile.TemporaryDirectory() as folder:
            target = hub.new_project("legacy", "godot", Path(folder), mcp_profile="management")
            config = target / ".mcp.json"
            config.write_text('{"mcpServers":{"local":{"command":"fixture"}}}', encoding="utf-8")
            original = config.read_bytes()
            self.assertEqual(0, launch(target, {}, client="codex"))
            self.assertEqual({"clickup"}, set(flags.call_args.args[-1]))
            self.assertEqual(0, launch(target, {}, client="codex", mcp_profile="minimal"))
            self.assertEqual({}, flags.call_args.args[-1])
            self.assertEqual("management", self.manifest(target)["mcp_profile"])
            manifest_path = target / ".agent-hub/manifest.json"
            legacy = self.manifest(target)
            del legacy["hub_revision"]
            del legacy["mcp_profile"]
            manifest_path.write_text(json.dumps(legacy), encoding="utf-8")
            before_update = manifest_path.read_bytes()
            with self.assertRaisesRegex(ValueError, "explicit update"):
                launch(target, {}, client="codex")
            self.assertEqual(before_update, manifest_path.read_bytes())
            update(hub.ROOT, target)
            self.assertEqual(0, launch(target, {}, client="codex"))
            self.assertEqual({}, flags.call_args.args[-1])
            self.assertEqual("core", self.manifest(target)["profile"])
            legacy = self.manifest(target)
            del legacy["profile"]
            manifest_path.write_text(json.dumps(legacy), encoding="utf-8")
            before = manifest_path.read_bytes()
            with self.assertRaisesRegex(ValueError, "installation profile in manifest"):
                update(hub.ROOT, target)
            with self.assertRaisesRegex(ValueError, "installation profile in manifest"):
                launch(target, {}, client="codex", mcp_profile="full")
            self.assertEqual(3, client.call_count)
            self.assertEqual(before, manifest_path.read_bytes())
            self.assertEqual(original, config.read_bytes())

    @patch("scripts.bootstrap.probe_memory", return_value={"state": "unreachable"})
    def test_installation_inheritance(self, probe):
        with tempfile.TemporaryDirectory() as folder:
            path = hub.new_project("profile-test", hub.PROJECT_KINDS[0], Path(folder))
            self.assertFalse((path / ".mcp.json").exists())
            self.assertEqual("minimal", update(hub.ROOT, path)["installation"]["mcp"]["profile"])
            raw = '{"mcpServers":{"other":{"command":"fixture"}}}'
            (path / ".mcp.json").write_text(raw, encoding="utf-8")
            bootstrap(hub.ROOT, path, False, mcp_profile="gamedev")
            self.assertEqual("gamedev", update(hub.ROOT, path)["installation"]["mcp"]["profile"])
            self.assertEqual(raw, (path / ".mcp.json").read_text(encoding="utf-8"))

    @patch("scripts.mcp_profiles.codex_query", return_value=b"apps stable false\nplugins stable false")
    def test_codex_verifies_effective_server_selection(self, query):
        server = selected_servers(hub.ROOT, "github")["technical_docs"]
        transport = {"type": "streamable_http", "url": server["url"]}
        fixture = {"fixture": {"enabled": True}, "github": {"enabled": False}}
        with patch("scripts.mcp_profiles.codex_inventory", side_effect=[
            fixture, {**fixture, "fixture": {"enabled": False}, "technical_docs": {"enabled": True, "transport": transport}}
        ]):
            flags = codex_flags("codex", ".", {}, selected_servers(hub.ROOT, "github"))
        self.assertIn("mcp_servers.fixture.enabled=false", flags)
        self.assertNotIn("mcp_servers.github.enabled=true", flags)
        self.assertEqual(["--disable", "apps", "--disable", "plugins"], flags[:4])
        with patch("scripts.mcp_profiles.codex_inventory", return_value=fixture):
            with self.assertRaisesRegex(ValueError, "could not be applied"):
                codex_flags("codex", ".", {}, {})
        with patch("scripts.mcp_profiles.codex_inventory",
                   return_value={"github": {"enabled": True, "transport": {"command": "fixture"}}}):
            with self.assertRaisesRegex(ValueError, "registered endpoint"):
                codex_flags("codex", ".", {}, selected_servers(hub.ROOT, "github"))
        for changed in ({**transport, "url": "https://fixture.invalid/mcp"},
                        {**transport, "type": "stdio"}):
            with patch("scripts.mcp_profiles.codex_inventory", side_effect=[
                fixture, {"technical_docs": {"enabled": True, "transport": changed}}
            ]):
                with self.assertRaisesRegex(ValueError, "transport or endpoint"):
                    codex_flags("codex", ".", {}, selected_servers(hub.ROOT, "github"))
        query.return_value = b"apps stable true\nplugins stable false"
        with self.assertRaisesRegex(ValueError, "Apps and plugins"):
            codex_flags("codex", ".", {}, {})


if __name__ == "__main__":
    unittest.main()
