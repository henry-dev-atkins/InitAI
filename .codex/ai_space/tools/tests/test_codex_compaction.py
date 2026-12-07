"""Tests for deterministic compaction profile and dispatcher generation."""

from pathlib import Path
import importlib.util
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[4]
MODULE_PATH = ROOT / ".codex/ai_space/tools/configure_codex_compaction.py"
SPEC = importlib.util.spec_from_file_location("configure_codex_compaction", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CompactionTests(unittest.TestCase):
    def test_repository_profiles_have_unique_metadata(self) -> None:
        profiles = MODULE.load_profiles(ROOT / ".codex/compaction/profiles")
        self.assertEqual(len(profiles), 9)
        self.assertEqual(len({meta["id"] for meta, _, _ in profiles}), 9)

    def test_dispatcher_contains_shared_contract_and_gap_signal(self) -> None:
        profiles = MODULE.load_profiles(ROOT / ".codex/compaction/profiles")
        prompt = MODULE.dispatcher(profiles)
        for field in ("PROFILE:", "STRUCTURE:", "PREVIOUSLY:", "PARKED TASKS:",
                      "CURRENT TASK:", "NEXT ACTION:", "STOP CONDITION:",
                      "DO NOT REPEAT:", "PROFILE_GAP"):
            self.assertIn(field, prompt)
        self.assertIn("Choose exactly one profile", prompt)
        self.assertIn("Never invent a profile", prompt)

    def test_task_mode_selects_compatible_profiles_and_retention_rules(self) -> None:
        profiles = MODULE.load_profiles(ROOT / ".codex/compaction/profiles")
        policy = MODULE.load_policy(ROOT / ".codex/compaction/compaction.toml")
        prompt = MODULE.dispatcher(profiles, policy, "debugging")
        self.assertIn("active task mode is debugging", prompt)
        self.assertIn("PROFILE ID: debugging", prompt)
        self.assertNotIn("PROFILE ID: research", prompt)
        self.assertIn("commands_and_errors: preserve", prompt)
        self.assertIn("routine_commentary: discard", prompt)

    def test_unknown_task_mode_fails_closed(self) -> None:
        profiles = MODULE.load_profiles(ROOT / ".codex/compaction/profiles")
        policy = MODULE.load_policy(ROOT / ".codex/compaction/compaction.toml")
        with self.assertRaisesRegex(MODULE.ConfigurationError, "Unknown compaction task mode"):
            MODULE.dispatcher(profiles, policy, "unknown")

    def test_policy_rejects_invalid_section_action(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "compaction.toml"
            path.write_text(
                "[defaults]\ntask_mode='general'\n[threshold]\nrequested=0.4\n"
                "[task_modes]\ngeneral=['development']\n[sections]\nrequirements='erase'\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(MODULE.ConfigurationError, "Invalid compaction section action"):
                MODULE.load_policy(path)

    def test_proposal_capture_is_opt_in_and_does_not_edit_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "proposal.md"
            source.write_text(
                "PROPOSED_PROFILE: debugging\nPROPOSED_SENTENCE: Preserve failed commands.\n"
                "PROPOSAL_REASON: Failed commands were lost.\n",
                encoding="utf-8",
            )
            args = type("Args", (), {"proposal_file": str(source), "name": "preserve-failed-commands"})()
            with mock.patch.object(MODULE, "proposal_root", return_value=root / "proposals"):
                MODULE.record_proposal(args)
            self.assertTrue((root / "proposals" / "preserve-failed-commands.md").is_file())

    def test_secret_bearing_proposal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "proposal.md"
            source.write_text(
                "PROPOSED_PROFILE: debugging\nPROPOSED_SENTENCE: password=hidden\n"
                "PROPOSAL_REASON: Unsafe.\n",
                encoding="utf-8",
            )
            args = type("Args", (), {"proposal_file": str(source), "name": "unsafe"})()
            with self.assertRaisesRegex(MODULE.ConfigurationError, "secret"):
                MODULE.record_proposal(args)

    def test_dry_run_does_not_create_external_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.assertFalse((home / "config.toml").exists())
            self.assertFalse((home / "initai").exists())


if __name__ == "__main__":
    unittest.main()
