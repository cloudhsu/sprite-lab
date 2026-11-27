"""Write-once and reviewed-input safeguards without invoking any generator."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R022/run_job.py"
spec = importlib.util.spec_from_file_location("r022_dispatch", SOURCE)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class DispatchGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.base = self.project / "evidence/experiments/R022"
        self.base.mkdir(parents=True)
        runner.BASE, runner.PROJECT = self.base, self.project
        self.jobs = {}
        for group in "AB":
            job = self.base / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01"
            job.mkdir(parents=True)
            (job / "prompt.txt").write_text("frozen prompt")
            (job / "inputs.json").write_text('{"references": []}')
            self.jobs[group] = job
        self.proof = self.base / "contracts/preflight-v1.json"
        self.proof.parent.mkdir()
        self.proof.write_text(json.dumps({"status": "MODEL_TRIAL_ALLOWED", "bound_files": [
            {"path": str((job / name).relative_to(self.project)), "sha256": runner.sha(job / name)}
            for job in self.jobs.values() for name in ("prompt.txt", "inputs.json")]}))
        (self.project / "runtime").mkdir()
        (self.project / "runtime/generation-hold.json").write_text(json.dumps({"active": True,
            "allowed_trial_jobs": {job.name: {"preflight": str(self.proof.relative_to(self.project)),
                "preflight_sha256": runner.sha(self.proof)} for job in self.jobs.values()}}))

    def test_exact_reviewed_packet_can_be_checked_without_dispatch(self):
        self.assertEqual(runner.validate("A"), self.jobs["A"])
        self.assertFalse((self.jobs["A"] / "request.json").exists())

    def test_changed_prompt_refused(self):
        (self.jobs["A"] / "prompt.txt").write_text("unreviewed change")
        with self.assertRaisesRegex(ValueError, "Reviewed input changed"):
            runner.validate("A")

    def test_started_attempt_cannot_be_retried(self):
        (self.jobs["A"] / "dispatch.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Attempt already started"):
            runner.validate("A")

    def test_changed_preflight_refused(self):
        self.proof.write_text(self.proof.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "Preflight changed"):
            runner.validate("A")

    def test_second_job_requires_finished_first_and_known_mapping(self):
        with self.assertRaisesRegex(ValueError, "A must finish"):
            runner.validate("B")
        (self.jobs["A"] / "execution.json").write_text("{}")
        (self.base / "checks").mkdir()
        (self.base / "checks/continue-B.json").write_text(json.dumps({"status": "UNKNOWN", "actual_image_calls_A": 1}))
        with self.assertRaisesRegex(ValueError, "mapping is unknown"):
            runner.validate("B")
