import os
import tomllib
import unittest
from unittest.mock import patch

from scripts import launch_codex


class LaunchCodexTests(unittest.TestCase):
    @patch("scripts.launch_codex.subprocess.run")
    @patch("scripts.launch_codex.load_dpapi")
    @patch("scripts.launch_codex.shutil.which", return_value="codex")
    def test_default_disables_standalone_without_loading_credential(self, which, decrypt, run):
        with patch.dict(os.environ, {"GITHUB_PAT_TOKEN": "synthetic"}):
            launch_codex.main(["--credential-path", "unused.enc"])
        decrypt.assert_not_called()
        self.assertNotIn("GITHUB_PAT_TOKEN", run.call_args.kwargs["env"])
        self.assertIn("mcp_servers.github.enabled=false", run.call_args.args[0])

    @patch("scripts.launch_codex.sys")
    @patch("scripts.launch_codex.subprocess.run")
    @patch("scripts.launch_codex.load_dpapi", return_value="synthetic")
    @patch("scripts.launch_codex.shutil.which", return_value="codex")
    def test_opt_in_uses_existing_credential_only_in_child_environment(self, which, decrypt, run, sys):
        sys.platform = "win32"
        launch_codex.main(["--standalone-github", "--credential-path", "explicit.enc"])
        self.assertEqual("explicit.enc", decrypt.call_args.args[0].name)
        command = run.call_args.args[0]
        self.assertNotIn("synthetic", command)
        self.assertEqual("synthetic", run.call_args.kwargs["env"]["GITHUB_PAT_TOKEN"])
        config = tomllib.loads(command[-1])["mcp_servers"]["github"]
        self.assertTrue(config["enabled"])
        self.assertEqual("https://api.githubcopilot.com/mcp/", config["url"])
        self.assertEqual({"X-MCP-Readonly": "true"}, config["http_headers"])
