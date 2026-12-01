import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from core import Engine, Error, conflicts
from repositories import load_manifest, qualify, split_qualified


class RepositoryManifestTests(unittest.TestCase):
    def test_engine_completes_a_qualified_cross_repository_write(self):
        source = Path(__file__).resolve().parents[3]
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory) / "home"
            shutil.copytree(source, home, ignore=shutil.ignore_patterns("__pycache__", "sessions", "temp", ".git"))
            service = home / "service"
            service.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "init", str(service)], check=True, capture_output=True, text=True)
            manifest = home / "repositories.json"
            manifest.write_text(json.dumps({"repositories": [{"id": "service", "root": "service", "write": True}]}), encoding="utf-8")
            engine = Engine(home)
            engine.repository_manifest = [{"id": "service", "root": service.resolve().as_posix(), "write": True}]
            workflow = {
                "workflow": {"id": "qualified-write", "description": "qualified write"},
                "inputs": {"required": ["objective"]},
                "nodes": {
                    "write": {"stage": "implement", "skills": ["implement"], "agent": "self", "executor": "local", "depends_on": [], "inputs": {"objective": "$input.objective"}, "write": ["service::src"]},
                    "done": {"stage": "done", "skills": ["done-enough"], "agent": "self", "executor": "local", "depends_on": ["write"], "inputs": {"objective": "$input.objective", "write": "write.changes"}},
                },
                "completion": {"node": "done"},
            }
            run = engine.start(workflow, {"objective": "write to service"}, retain=False, write_scope=["service::src"])
            claim = engine.claim(run, "write", "worker")
            target = service / "src"
            target.mkdir()
            (target / "result.txt").write_text("qualified", encoding="utf-8")
            status = engine.complete(run, "write", claim["token"], {"verdict": "pass", "output": {"summary": "qualified", "checks": []}, "evidence": [{"kind": "observation", "detail": "qualified repository write"}], "changed_files": ["service::src/result.txt"]})
            self.assertEqual(status, "running", engine.get(run)["nodes"]["write"]["result"])
            gate = engine.claim(run, "done", "gatekeeper")
            output = {"outcome": "complete", "criteria": [{"id": c["id"], "status": "pass", "evidence_refs": ["write:1"]} for c in gate["acceptance_criteria"]], "remaining": []}
            self.assertEqual(engine.complete(run, "done", gate["token"], {"verdict": "done", "output": output, "evidence": [{"kind": "observation", "detail": "qualified repository write completed"}], "changed_files": []}), "completed")
            self.assertEqual(engine.get(run)["repository_inventory"]["service"], ["src/result.txt"])

    def test_manifest_requires_git_roots_and_qualifies_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            repo = home / "service"
            (repo / ".git").mkdir(parents=True)
            manifest = home / "repositories.json"
            manifest.write_text(json.dumps({"repositories": [{"id": "service", "root": "service", "write": True}]}), encoding="utf-8")
            repositories = load_manifest(home, manifest)
            value = qualify(repositories, "service", "src/app.py")
            self.assertEqual(value, "service::src/app.py")
            self.assertEqual(split_qualified(value), ("service", "src/app.py"))

    def test_unknown_and_escaping_paths_are_rejected(self):
        with self.assertRaises(Error):
            qualify({}, "missing", "src/app.py")
        with self.assertRaises(Error):
            split_qualified("service::../outside.py")

    def test_duplicate_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            repo = home / "service"
            (repo / ".git").mkdir(parents=True)
            manifest = home / "repositories.json"
            manifest.write_text(json.dumps({"repositories": [
                {"id": "service", "root": "service"},
                {"id": "service", "root": "service"},
            ]}), encoding="utf-8")
            with self.assertRaises(Error):
                load_manifest(home, manifest)

    def test_qualified_scopes_schedule_only_real_repository_conflicts(self):
        base = {"read": [], "write": [], "resources": []}
        same_a = {**base, "write": ["service::src"]}
        same_b = {**base, "read": ["service::src/app.py"]}
        other = {**base, "read": ["worker::src/app.py"]}
        self.assertTrue(conflicts(same_a, same_b))
        self.assertFalse(conflicts(same_a, other))


if __name__ == "__main__":
    unittest.main()
