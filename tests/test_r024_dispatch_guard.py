"""Existing-session/packet/write-once safeguards without model calls."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R024/dispatch.py"
spec = importlib.util.spec_from_file_location("r024_dispatch", SOURCE)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class R024DispatchGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = Path(self.temp.name)
        self.base = self.app / "evidence/experiments/R024"
        (self.base / "inputs").mkdir(parents=True)
        (self.base / "contracts").mkdir()
        (self.base / "checks").mkdir()
        (self.app / "runtime").mkdir()
        guard.BASE, guard.APP = self.base, self.app
        (self.app / "actors.json").write_text(json.dumps({"luna": {"session_id": "existing-role", "requested_model": "gpt-6-luna"}}))
        references = []
        for i in range(4):
            ref = self.base / "inputs" / f"{i}.png"
            ref.write_bytes(b"only hash fixture, no generator")
            references.append({"path": str(ref), "sha256": guard.sha(ref)})
        files = []
        self.jobs = {}
        for group in "AD":
            job = self.base / "attempts" / f"R024-SE-F03-RIGHT-{group}-A01"
            job.mkdir(parents=True)
            (job / "prompt.txt").write_text("exact prompt")
            (job / "inputs.json").write_text(json.dumps({"references": references}))
            (job / "tool-packet.json").write_text(json.dumps({"prompt": "exact prompt", "referenced_image_paths": [v["path"] for v in references], "transparent_background": True}))
            files += [job / name for name in ("prompt.txt", "inputs.json", "tool-packet.json")]
            self.jobs[group] = job
        proof = self.base / "contracts/preflight-v1.json"
        proof.write_text(json.dumps({"status": "MODEL_TRIAL_ALLOWED", "session_id": "existing-role", "requested_model": "gpt-6-luna",
            "bound_files": [{"path": str(p.relative_to(self.app)), "sha256": guard.sha(p)} for p in files]}))
        (self.app / "runtime/generation-hold.json").write_text(json.dumps({"active": True, "allowed_trial_jobs": {
            job.name: {"preflight": str(proof.relative_to(self.app)), "preflight_sha256": guard.sha(proof)} for job in self.jobs.values()}}))

    def test_exact_packet_validates_without_dispatch(self):
        self.assertEqual(guard.validate("A")[0], self.jobs["A"])
        self.assertFalse((self.jobs["A"] / "dispatch.json").exists())

    def test_modified_packet_refused(self):
        path = self.jobs["A"] / "tool-packet.json"
        path.write_text(path.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "Reviewed bytes changed"):
            guard.validate("A")

    def test_started_attempt_refused(self):
        (self.jobs["A"] / "dispatch.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "already started"):
            guard.validate("A")

    def test_replacement_session_refused(self):
        (self.app / "actors.json").write_text(json.dumps({"luna": {"session_id": "replacement", "requested_model": "gpt-6-luna"}}))
        with self.assertRaisesRegex(ValueError, "role identity changed"):
            guard.validate("A")

    def test_treatment_requires_known_unchanged_control_artifact(self):
        (self.base / "checks/continue-D.json").write_text(json.dumps({"status": "UNKNOWN", "actual_image_calls_A": 1, "raw_sha256_A": "unknown"}))
        with self.assertRaisesRegex(ValueError, "mapping unknown"):
            guard.validate("D")
