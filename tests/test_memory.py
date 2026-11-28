import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import memory as m  # noqa: E402


class Proc:
    pid = 4242


class MemoryConfigTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.p1, self.p2 = self.tmp / "p1", self.tmp / "p2"
        self.p1.mkdir()
        self.p2.mkdir()
        self.free = mock.patch.object(m, "_port_free", return_value=True)
        self.free.start()
        self.addCleanup(self.free.stop)

    def test_configure_idempotent_and_preserves_servers(self):
        (self.p1 / ".mcp.json").write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}))
        (self.p1 / ".gitignore").write_text("node_modules/\n")
        first = m.configure(ROOT, self.p1)
        second = m.configure(ROOT, self.p1)
        self.assertTrue(first["mcp_changed"] and first["gitignore_changed"])
        self.assertFalse(second["mcp_changed"] or second["gitignore_changed"] or second["config_changed"])
        servers = json.loads((self.p1 / ".mcp.json").read_text())["mcpServers"]
        self.assertEqual(set(servers), {"other", "agentmemory"})
        self.assertEqual(servers["agentmemory"]["env"]["AGENTMEMORY_URL"], f"http://127.0.0.1:{first['port']}")
        lines = (self.p1 / ".gitignore").read_text().splitlines()
        self.assertEqual(lines.count(".agent-hub/memory/"), 1)
        self.assertIn("node_modules/", lines)

    def test_codex_is_opt_in_and_idempotent(self):
        self.assertTrue(m.configure_codex(ROOT, self.p1)["codex_changed"])
        self.assertFalse(m.configure_codex(ROOT, self.p1)["codex_changed"])
        cfg = tomllib.loads((self.p1 / ".codex/config.toml").read_text())
        self.assertEqual({"agentmemory"}, set(cfg["mcp_servers"]))
        self.assertFalse((self.p1 / ".mcp.json").exists())
        self.assertFalse((m.mem_dir(self.p1) / "memory.pid").exists())

    def test_no_secrets_or_provider_in_config(self):
        m.configure(ROOT, self.p1)
        text = (self.p1 / ".mcp.json").read_text() + (self.p1 / ".agent-hub/memory/config.json").read_text()
        self.assertNotIn("SECRET", text.upper().replace("AGENTMEMORY_DATA_DIR", ""))
        cfg = m.read_config(self.p1)
        self.assertEqual((cfg["host"], cfg["embeddings"], cfg["llm_provider"], cfg["capture_hooks"]),
                         ("127.0.0.1", "off", None, False))

    def test_isolation_distinct_dirs_and_ports(self):
        a = m.configure(ROOT, self.p1)
        b = m.configure(ROOT, self.p2, taken=(a["port"],))
        self.assertNotEqual(a["port"], b["port"])
        self.assertNotEqual(m.mem_dir(self.p1), m.mem_dir(self.p2))
        e1 = json.loads((self.p1 / ".mcp.json").read_text())["mcpServers"]["agentmemory"]["env"]
        e2 = json.loads((self.p2 / ".mcp.json").read_text())["mcpServers"]["agentmemory"]["env"]
        self.assertNotEqual(e1["AGENTMEMORY_DATA_DIR"], e2["AGENTMEMORY_DATA_DIR"])

    def test_port_kept_across_reconfigure_and_validated(self):
        port = m.configure(ROOT, self.p1)["port"]
        self.assertEqual(m.configure(ROOT, self.p1)["port"], port)
        with self.assertRaises(ValueError):
            m.configure(ROOT, self.p2, port=80)

    def test_invalid_mcp_json_is_not_overwritten(self):
        (self.p1 / ".mcp.json").write_text("{bad")
        with self.assertRaises(ValueError):
            m.configure(ROOT, self.p1)
        self.assertEqual((self.p1 / ".mcp.json").read_text(), "{bad")

    def test_service_env_strips_keys_and_redirects_home(self):
        m.configure(ROOT, self.p1)
        cfg = m.read_config(self.p1)
        env = m.service_env(self.p1, cfg, {"ANTHROPIC_API_KEY": "k", "OPENAI_API_KEY": "k", "PATH": "p"})
        self.assertNotIn("ANTHROPIC_API_KEY", env)
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertEqual(env["AGENTMEMORY_AUTO_COMPRESS"], "false")
        self.assertTrue(env["USERPROFILE"].startswith(str(m.mem_dir(self.p1))))
        self.assertTrue(env["HOME"].startswith(str(m.mem_dir(self.p1))))


class MemoryServiceTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.p = Path(self._tmp.name) / "p"
        self.p.mkdir()
        with mock.patch.object(m, "_port_free", return_value=True):
            m.configure(ROOT, self.p)
        self.md = m.mem_dir(self.p)

    def test_status_states(self):
        self.assertEqual(m.status(self.p, alive=lambda p: False, probe=lambda p: False)["state"], "stopped")
        (self.md / "memory.pid").write_text(json.dumps({"pid": 7}))
        self.assertEqual(m.status(self.p, alive=lambda p: False, probe=lambda p: False)["state"], "stale-pid")
        self.assertEqual(m.status(self.p, alive=lambda p: True, probe=lambda p: True)["state"], "running")
        self.assertEqual(m.status(self.p, alive=lambda p: True, probe=lambda p: False)["state"], "starting-or-unhealthy")
        self.assertEqual(m.status(Path(self._tmp.name) / "none", probe=lambda p: True)["state"], "unconfigured")

    def test_start_spawns_node_with_port_datadir_and_records_pid(self):
        popen = mock.Mock(return_value=Proc())
        with mock.patch.object(m, "_port_free", return_value=True), \
                mock.patch.object(m, "health", return_value=True), \
                mock.patch.object(m, "_compose_state", return_value=True), \
                mock.patch.object(m.shutil, "which", return_value="node"), \
                mock.patch.object(m, "listener_pids", return_value=[4243]), \
                mock.patch.object(m, "checkout", return_value=ROOT / "scripts"), \
                mock.patch.object(Path, "is_file", return_value=True):
            with mock.patch.object(m, "_pid_alive", return_value=False):
                res = m.start(ROOT, self.p, popen=popen, wait=1, sleep=lambda s: None)
        cmd = popen.call_args[0][0]
        port = m.read_config(self.p)["port"]
        self.assertIn(str(port), cmd)
        self.assertIn("--data-dir", cmd)
        self.assertEqual(popen.call_args[1]["env"]["AGENTMEMORY_DATA_DIR"], str(self.md / "data"))
        self.assertEqual(json.loads((self.md / "memory.pid").read_text())["pids"], [4242, 4243])
        self.assertEqual(res["action"], "started")

    def test_start_requires_configuration_and_build(self):
        with self.assertRaises(ValueError):
            m.start(ROOT, Path(self._tmp.name) / "unconfigured")
        with mock.patch.object(m, "checkout", return_value=Path(self._tmp.name) / "nope"):
            with self.assertRaises(RuntimeError):
                m.start(ROOT, self.p, popen=mock.Mock())

    def test_stop_refuses_unverified_runtime_without_calling_upstream(self):
        run = mock.Mock()
        with mock.patch.object(m, "_port_free", return_value=False):
            result = m.stop(ROOT, self.p, run=run)
        self.assertEqual("stop-refused-unverified", result["action"])
        run.assert_not_called()

    def test_stop_never_calls_upstream_for_legacy_pidfile(self):
        run = mock.Mock()
        legacy = self.md / "home" / ".agentmemory" / "worker.pid"
        legacy.parent.mkdir()
        legacy.write_text("7")
        with mock.patch.object(m, "_port_free", return_value=True):
            self.assertEqual("stopped", m.stop(ROOT, self.p, run=run)["state"])
        run.assert_not_called()
        self.assertTrue(legacy.exists())

    def test_stop_uses_project_compose_and_preserves_state_on_failure(self):
        port = m.read_config(self.p)["port"]
        data = self.md / "data" / m.INSTANCE_DIR
        data.mkdir()
        state = {"kind": "compose", "restPort": port, "composePid": 7,
                 "namespace": f"agentmemory-{port}", "file": str(data / "compose" / "worker-compose.yaml"),
                 "stateDir": str(data / "compose-state"), "engineUrl": f"ws://127.0.0.1:{port + 46023}"}
        state_path = data / "engine-state.json"
        state_path.write_text(json.dumps(state))
        run = mock.Mock(return_value=mock.Mock(returncode=1))
        with mock.patch.object(m.shutil, "which", return_value="node"), \
                mock.patch.object(m, "checkout", return_value=ROOT), \
                mock.patch.object(Path, "is_file", return_value=True):
            result = m.stop(ROOT, self.p, run=run)
        self.assertEqual("stop-incomplete", result["action"])
        self.assertIn("--instance", run.call_args.args[0])
        self.assertTrue(state_path.exists())

    def test_recover_removes_stale_pid_and_lock_then_starts(self):
        (self.md / "memory.pid").write_text(json.dumps({"pid": 9}))
        lock = self.md / "data/compose/worker-compose.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_text("x")
        with mock.patch.object(m, "stop", return_value={"state": "stopped"}), mock.patch.object(m, "_pid_alive", return_value=False), \
                mock.patch.object(m, "start", return_value={"action": "started"}) as st:
            res = m.recover(ROOT, self.p)
        self.assertFalse(lock.exists())
        self.assertIn("data/compose/worker-compose.lock", res["removed"])
        st.assert_called_once()

    def test_listener_pids_parses_netstat_for_loopback_ports_only(self):
        out = ("  TCP    127.0.0.1:3430         0.0.0.0:0              LISTENING       11\n"
               "  TCP    0.0.0.0:3432           0.0.0.0:0              LISTENING       12\n"
               "  TCP    127.0.0.1:49453        0.0.0.0:0              LISTENING       13\n"
               "  TCP    127.0.0.1:9999         0.0.0.0:0              LISTENING       14\n")
        fake = mock.Mock(return_value=mock.Mock(stdout=out))
        with mock.patch.object(m.os, "name", "nt"):
            self.assertEqual(m.listener_pids(3430, run=fake), [11, 13])


if __name__ == "__main__":
    unittest.main()
