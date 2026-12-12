import json
from pathlib import Path
import tempfile
import unittest

from scripts.evaluate import load_runs, summarize


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.add_run("claudex-one")

    def add_run(self, name, **changes):
        directory = self.root / name
        directory.mkdir()
        result = {"mode": "review", "roles": {"host": "claude"}, "provider": "codex",
                  "repo": "private-checkout", "plan_sha256": "a", "head": "base",
                  "requested_model": "model-one", "requested_effort": "high",
                  "started_at": 1, "status": "completed", "elapsed_seconds": 10,
                  "response": {"verdict": "REVISE", "summary": "private-text",
                               "findings": [{"id": "F1"}, {"id": "F2"}]}, **changes}
        (directory / "result.json").write_text(json.dumps(result), encoding="utf-8")
        return directory

    def report(self, labels=None):
        return summarize(load_runs(self.root, labels or {}))

    def test_failures_and_unfinished_runs_never_contribute_verdicts_or_times(self):
        self.add_run("claudex-two", status="failed", elapsed_seconds=1000)
        self.add_run("claudex-three", status="running", elapsed_seconds=None)
        self.add_run("claudex-four", mode="build")
        report = self.report({"claudex-two": {"failure": "usage_limit"}})
        self.assertEqual(report["turns"], 3)
        row, = report["routes"]
        self.assertEqual((row["failed"], row["usage_limits"], row["unfinished"]), (1, 1, 1))
        self.assertEqual(row["median_completed_seconds"], 10)
        self.assertEqual(row["verdicts"], {"REVISE": 1})
        self.assertEqual((row["unlabeled"], row["observed_match"]), (2, 0))
        self.assertNotIn("private", json.dumps(report))

    def test_sidecars_combine_with_history_and_require_explicit_repair_links(self):
        directory = self.add_run("claudex-two", plan_sha256="b", started_at=2, elapsed_seconds=21,
                                 observed_models=["model-one"])
        self.assertEqual(self.report()["repair_chain_lengths"], [])
        (directory / "evaluation.json").write_text(json.dumps(
            {"repair_of": "claudex-one", "deferred": ["F2"]}), encoding="utf-8")
        report = self.report({"claudex-one": {"accepted": ["F1"], "rejected": ["F2"]}})
        row, = report["routes"]
        self.assertEqual((row["accepted"], row["rejected"], row["deferred"], row["unlabeled"]), (1, 1, 1, 1))
        self.assertEqual((row["median_completed_seconds"], row["observed_match"]), (15.5, 1))
        self.assertEqual(report["repair_chain_lengths"], [1])
        with self.assertRaises(ValueError):
            self.report({"claudex-two": {}})

    def test_ambiguous_decisions_and_unchanged_inputs_are_refused(self):
        self.add_run("claudex-two", started_at=2)
        for label in ({"accepted": ["F1", "F1"]}, {"rejected": ["missing"]},
                      {"accepted": ["F1"], "deferred": ["F1"]}, {"repair_of": "claudex-one"},
                      {"failure": "usage_limit"}):
            with self.subTest(label=label), self.assertRaises(ValueError):
                self.report({"claudex-two": label})

    def test_only_fresh_comparable_inputs_are_candidates(self):
        self.add_run("claudex-two", requested_model="model-two", previous="prior")
        self.add_run("claudex-three", requested_model="model-two", head=None)
        self.add_run("claudex-four", requested_model="model-two", mode="inspect", snapshot={"sha256": "one"})
        self.add_run("claudex-five", mode="inspect", snapshot={"sha256": "two"})
        self.assertEqual(self.report()["matched_input_candidates"], 0)
        self.add_run("claudex-six", requested_model="model-two")
        self.add_run("claudex-seven", mode="inspect", snapshot={"sha256": "one"})
        self.assertEqual(self.report()["matched_input_candidates"], 2)
        self.assertEqual(len(self.report()["routes"]), 4)
