"""Bound pair budget, no duplicate invocation, and byte-preserving hold closure."""
from pathlib import Path
import copy
import importlib.util
import json
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


def load(name,filename):
    p=ROOT/"sprite-layer-lab/evidence/experiments/R028"/filename
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


guard=load("r028_guard_tests","dispatch.py")
closer=load("r028_close_tests","close_hold.py")


class BoundedPairTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.app=Path(temp.name);self.base=self.app/"evidence/experiments/R028"
        for name in ("inputs","contracts","checks"):(self.base/name).mkdir(parents=True)
        (self.app/"runtime").mkdir()
        guard.BASE,guard.APP=self.base,self.app;closer.BASE,closer.APP=self.base,self.app
        (self.app/"actors.json").write_text(json.dumps({"luna":{"session_id":"same-existing-role","requested_model":"gpt-6-luna"}}))
        self.refs=[];self.jobs={};bound=[]
        for i in range(4):
            p=self.base/"inputs"/f"{i}.png";p.write_bytes(b"Synthetic hash fixture, not actual image")
            self.refs.append({"path":str(p),"sha256":guard.sha(p)})
        for key,name in guard.JOBS.items():
            job=self.base/"attempts"/name;job.mkdir(parents=True);self.jobs[key]=job
            (job/"prompt.txt").write_text("exact reviewed task")
            (job/"inputs.json").write_text(json.dumps({"references":self.refs}))
            (job/"tool-packet.json").write_text(json.dumps({"prompt":"exact reviewed task","referenced_image_paths":[r["path"] for r in self.refs],"transparent_background":True}))
            bound += [{"path":str(p.relative_to(self.app)),"sha256":guard.sha(p)} for p in (job/"prompt.txt",job/"inputs.json",job/"tool-packet.json")]
        self.proof={"status":"MODEL_TRIAL_ALLOWED","session_id":"same-existing-role","requested_model":"gpt-6-luna","job_ids":guard.JOBS,
            "budget":{"total_image_calls":2,"per_job":1,"automatic_retry":0},"bound_files":bound}
        self.original={"active":True,"reason":"Keep owner correction hold; unusual spacing is intentional", "allowed_trial_jobs":{"legacy":{"keep":"untouched"}},
            "completed_trial_jobs":["R027-SE-F03-WEAPON-B01"]}
        original=(json.dumps(self.original,indent=2)+"\n").replace("\n","\r\n").encode()
        (self.base/"contracts/hold-before-R028.json").write_bytes(original)
        self.refresh()

    def refresh(self):
        p=self.base/"contracts/preflight-v1.json";p.write_text(json.dumps(self.proof))
        self.hold=copy.deepcopy(self.original)
        self.hold["allowed_trial_jobs"].update({job.name:{"preflight":str(p.relative_to(self.app)),"preflight_sha256":guard.sha(p)} for job in self.jobs.values()})
        (self.app/"runtime/generation-hold.json").write_text(json.dumps(self.hold))

    def mapped_A(self):
        raw=self.jobs["A"]/"raw.png";raw.write_bytes(b"Exact mapped artifact fixture")
        (self.base/"checks/continue-B.json").write_text(json.dumps({"status":"EXACT_CALL_MAPPED","job_key":"A","actual_image_calls":1,"raw_sha256":guard.sha(raw)}))

    def test_A_guard_is_read_only(self):
        self.assertEqual(guard.validate("A")[0],self.jobs["A"])
        self.assertFalse((self.jobs["A"]/"dispatch.json").exists())

    def test_B_requires_exact_A(self):
        with self.assertRaisesRegex(ValueError,"mapping unknown"):guard.validate("B")
        self.mapped_A();self.assertEqual(guard.validate("B")[0],self.jobs["B"])

    def test_changed_prior_artifact_blocks_B(self):
        self.mapped_A();(self.jobs["A"]/"raw.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"unknown or changed"):guard.validate("B")

    def test_extra_budget_is_rejected(self):
        self.proof["budget"]["total_image_calls"]=3;self.refresh()
        with self.assertRaisesRegex(ValueError,"budget"):guard.validate("A")

    def test_started_job_cannot_be_dispatched_again(self):
        (self.jobs["A"]/"dispatch.json").write_text("already attempted")
        with self.assertRaisesRegex(ValueError,"already started"):guard.validate("A")

    def test_changed_reference_blocks_before_call(self):
        Path(self.refs[0]["path"]).write_bytes(b"different")
        with self.assertRaisesRegex(ValueError,"Reference bytes changed"):guard.validate("A")

    def test_changed_role_cannot_use_proof(self):
        (self.app/"actors.json").write_text(json.dumps({"luna":{"session_id":"replacement","requested_model":"gpt-6-luna"}}))
        with self.assertRaisesRegex(ValueError,"identity changed"):guard.validate("A")

    def test_spent_pair_closes_without_changing_legacy_bytes(self):
        for job in self.jobs.values():
            raw=job/"raw.png";raw.write_bytes(b"Mapped artifact fixture")
            (job/"selected-execution-evidence.json").write_text(json.dumps({"actual_image_calls":1,"artifact_byte_identity":True,"actual_packet_equals_authored":True,"raw_sha256":guard.sha(raw)}))
        closer.main()
        current=(self.app/"runtime/generation-hold.json").read_bytes();state=json.loads(current)
        self.assertTrue(state["active"])
        self.assertEqual(state["allowed_trial_jobs"],self.original["allowed_trial_jobs"])
        self.assertEqual(state["completed_trial_jobs"],["R027-SE-F03-WEAPON-B01",*guard.JOBS.values()])
        original=(self.base/"contracts/hold-before-R028.json").read_bytes()
        expected=original.replace(b'"R027-SE-F03-WEAPON-B01"',b'"R027-SE-F03-WEAPON-B01",\r\n    "R028-SE-F03-WEAPON-A-A01",\r\n    "R028-SE-F03-WEAPON-B-A01"')
        self.assertEqual(current,expected)


if __name__=="__main__":unittest.main()
