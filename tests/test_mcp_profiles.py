import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import hub
from scripts.bootstrap import bootstrap, update
from scripts.mcp_profiles import codex_flags, launch_claude, selected_servers
from tests.support import Isolated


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
        fixture = {"fixture": {"enabled": True}, "github": {"enabled": False}}
        with patch("scripts.mcp_profiles.codex_inventory", side_effect=[
            fixture, {**fixture, "fixture": {"enabled": False}, "technical_docs": {"enabled": True}}
        ]):
            flags = codex_flags("codex", ".", {}, selected_servers(hub.ROOT, "github"))
        self.assertIn("mcp_servers.fixture.enabled=false", flags)
        self.assertNotIn("mcp_servers.github.enabled=true", flags)
        self.assertEqual(["--disable", "apps", "--disable", "plugins"], flags[:4])
        with patch("scripts.mcp_profiles.codex_inventory", return_value=fixture):
            with self.assertRaisesRegex(ValueError, "could not be applied"):
                codex_flags("codex", ".", {}, {})
        query.return_value = b"apps stable true\nplugins stable false"
        with self.assertRaisesRegex(ValueError, "Apps and plugins"):
            codex_flags("codex", ".", {}, {})


if __name__ == "__main__":
    unittest.main()
