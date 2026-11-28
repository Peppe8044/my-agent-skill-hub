"""Self-contained checks for the deterministic hub CLI."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import hub
from tests.support import Isolated


class HubTests(Isolated, unittest.TestCase):
    def test_repository_validation(self):
        self.assertEqual([], hub.validate(), "Hub registry, agents and skills must be consistent")

    def test_required_policy(self):
        self.assertTrue(hub.MANDATORY_SKILLS.issubset(
            {p.parent.name for p in (hub.ROOT/"skills").glob("*/SKILL.md")}
        ))

    def test_agents_preload_skills_and_require_run_report(self):
        known = {p.parent.name for p in (hub.ROOT/"skills").glob("*/SKILL.md")}
        for path in sorted((hub.ROOT/".claude/agents").glob("*.md")):
            with self.subTest(agent=path.stem):
                self.assertEqual([], hub.check_agent_skills(path, known))

    def test_agent_skill_check_rejects_missing_and_unknown(self):
        known = {"token-budget", "documentation-ledger", "web-ui"}
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp)/"a.md"
            bad.write_text("---\nname: a\ndescription: x\n---\nbody\n", encoding="utf-8")
            self.assertTrue(any("missing `skills`" in e for e in hub.check_agent_skills(bad, known)))
            bad.write_text("---\nname: a\ndescription: x\nskills:\n  - web-ui\n  - nope\n---\nbody\n",
                           encoding="utf-8")
            errors = hub.check_agent_skills(bad, known)
            self.assertTrue(any("unknown skill `nope`" in e for e in errors))
            self.assertTrue(any("missing mandatory skills" in e for e in errors))
            self.assertTrue(any("Run report" in e for e in errors))

    def test_name_validation(self):
        self.assertEqual("valid-name", hub.slug("valid-name"))
        for invalid in ("../bad", "bad name", ".hidden", "", "a/" + "b" * 80):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    hub.slug(invalid)

    def test_project_creation_is_safe_and_has_doc_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = hub.new_project("test-project", "data-science", Path(tmp))
            self.assertEqual(json.loads((p/"project.json").read_text())["kind"],
                             "data-science")
            for filename in ("PROJECT_BRIEF.md", "STACK_DECISION.md",
                             "WORK_LOG.md", "QUALITY_REPORT.md", "HANDOFF.md",
                             "EXCEPTIONS.md"):
                self.assertTrue((p/filename).is_file(), filename)
            with self.assertRaises(FileExistsError):
                hub.new_project("test-project", "data-science", Path(tmp))

    def test_recommendation_is_conditional(self):
        candidates = hub.recommend({"kind": "data-science", "requirements": {
            "has_ml": True, "team_prefers_python": True
        }})
        self.assertEqual(candidates[0]["id"], "data-ml")
        self.assertTrue(candidates[0]["score"] > candidates[-1]["score"])
        candidates = hub.recommend({"kind": "sre", "requirements": {
            "needs_automation": True, "team_prefers_python": True
        }})
        self.assertIn(candidates[0]["id"], ("sre-tool", "automation"))

    def test_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            hub.recommend({"kind": "quantum", "requirements": {}})

    def test_readme_describes_limits(self):
        text = (hub.ROOT/"README.md").read_text(encoding="utf-8")
        self.assertIn("no", text.lower())
        self.assertIn("stack", text.lower())


if __name__ == "__main__":
    unittest.main()


class HubActiveExternalTests(unittest.TestCase):
    BLOB = b"line1\r\nline2\n"

    def _root(self, tmp):
        root = Path(tmp)
        (root / "skills/own").mkdir(parents=True)
        (root / "skills/own/SKILL.md").write_text("x", encoding="utf-8")
        (root / "registry").mkdir()
        sums = {"SKILL.md": hub._sha(self.BLOB)}
        reg = {"schema": 1, "repositories": {}, "agents": [], "skills": [
            {"id": "ECC--strategic-compact", "name": "strategic-compact", "tier": "active", "sha256": sums},
            {"id": "ECC--other", "name": "other", "tier": "active", "sha256": {"SKILL.md": "0" * 64}}]}
        (root / "registry/external_capabilities.json").write_text(json.dumps(reg), encoding="utf-8")
        return root

    def test_sync_installs_active_external_skills_and_validate_checks_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp)
            plan = {"status": "ok", "index": [{"name": "strategic-compact", "tier": "active"}], "files": {
                ".claude/skills/strategic-compact/SKILL.md": self.BLOB,
                ".agents/skills/strategic-compact/SKILL.md": self.BLOB,
                ".agent-hub/catalog/x.md": b"no"}}
            with mock.patch.object(hub, "plan_external", return_value=plan):
                count = hub.sync(root)
            self.assertEqual(4, count)
            self.assertTrue((root / ".agents/skills/strategic-compact/SKILL.md").is_file())
            self.assertFalse((root / ".agent-hub").exists())
            self.assertEqual([], hub.check_hub_active_external(root))
            (root / ".claude/skills/strategic-compact/SKILL.md").write_bytes(b"tampered")
            self.assertTrue(any("differs" in e for e in hub.check_hub_active_external(root)))
            (root / ".agents/skills/strategic-compact/SKILL.md").unlink()
            self.assertTrue(any("Missing" in e for e in hub.check_hub_active_external(root)))

    def test_sync_skips_external_when_plan_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp)
            with mock.patch.object(hub, "plan_external", return_value={"status": "unavailable: x"}):
                self.assertEqual(2, hub.sync(root))


if __name__ == "__main__":
    unittest.main()
