"""Three-job policy budgets and exact-artifact dependencies without paid calls."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

SOURCE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R027/dispatch.py"
spec=importlib.util.spec_from_file_location("r027_dispatch",SOURCE)
guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)


class ThreeJobDispatchTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.app=Path(self.temp.name);self.base=self.app/"evidence/experiments/R027"
        for name in ("inputs","contracts","checks"):(self.base/name).mkdir(parents=True)
        (self.app/"runtime").mkdir()
        guard.BASE,guard.APP=self.base,self.app
        (self.app/"actors.json").write_text(json.dumps({"luna":{"session_id":"existing-role","requested_model":"gpt-6-luna"}}))
        self.references=[]
        for i in range(4):
            p=self.base/"inputs"/f"{i}.png";p.write_bytes(b"Hash-only fixture, no actual image")
            self.references.append({"path":str(p),"sha256":guard.sha(p)})
        files=[];self.jobs={}
        for key,name in guard.JOBS.items():
            job=self.base/"attempts"/name;job.mkdir(parents=True)
            (job/"prompt.txt").write_text("exact task")
            (job/"inputs.json").write_text(json.dumps({"references":self.references}))
            (job/"tool-packet.json").write_text(json.dumps({"prompt":"exact task","referenced_image_paths":[r["path"] for r in self.references],"transparent_background":True}))
            files += [job/n for n in ("prompt.txt","inputs.json","tool-packet.json")]
            self.jobs[key]=job
        self.proof_path=self.base/"contracts/preflight-v1.json"
        self.proof={"status":"MODEL_TRIAL_ALLOWED","session_id":"existing-role","requested_model":"gpt-6-luna","job_ids":guard.JOBS,
            "budget":{"total_image_calls":3,"per_job":1,"automatic_retry":0},"bound_files":[{"path":str(p.relative_to(self.app)),"sha256":guard.sha(p)} for p in files]}
        self.refresh_proof()

    def refresh_proof(self):
        self.proof_path.write_text(json.dumps(self.proof))
        (self.app/"runtime/generation-hold.json").write_text(json.dumps({"active":True,"allowed_trial_jobs":{job.name:{"preflight":str(self.proof_path.relative_to(self.app)),"preflight_sha256":guard.sha(self.proof_path)} for job in self.jobs.values()}}))

    def map_prior(self,key):
        raw=self.jobs[key]/"raw.png";raw.write_bytes(b"Synthetic exact artifact fixture, not an image")
        name="continue-split.json" if key=="FULL" else "continue-WEAPON.json"
        (self.base/"checks"/name).write_text(json.dumps({"status":"EXACT_CALL_MAPPED","job_key":key,"actual_image_calls":1,"raw_sha256":guard.sha(raw)}))

    def test_full_guard_does_not_dispatch(self):
        self.assertEqual(guard.validate("FULL")[0],self.jobs["FULL"])
        self.assertFalse((self.jobs["FULL"]/"dispatch.json").exists())

    def test_armhand_requires_mapped_full(self):
        with self.assertRaisesRegex(ValueError,"Prior exact-call mapping unknown"):
            guard.validate("ARM_HAND")
        self.map_prior("FULL")
        self.assertEqual(guard.validate("ARM_HAND")[0],self.jobs["ARM_HAND"])

    def test_weapon_requires_both_actual_artifacts(self):
        self.map_prior("FULL")
        with self.assertRaisesRegex(ValueError,"ARM_HAND"):
            guard.validate("WEAPON")
        self.map_prior("ARM_HAND")
        self.assertEqual(guard.validate("WEAPON")[0],self.jobs["WEAPON"])

    def test_changed_prior_raw_stops_split(self):
        self.map_prior("FULL");(self.jobs["FULL"]/"raw.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"unknown or changed"):
            guard.validate("ARM_HAND")

    def test_changed_packet_stops_before_call(self):
        p=self.jobs["FULL"]/"tool-packet.json";p.write_text(p.read_text()+" ")
        with self.assertRaisesRegex(ValueError,"Reviewed bytes changed"):
            guard.validate("FULL")

    def test_started_job_is_write_once(self):
        (self.jobs["FULL"]/"dispatch.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"already started"):
            guard.validate("FULL")

    def test_wrong_role_or_extra_budget_refused(self):
        self.proof["budget"]["total_image_calls"]=4;self.refresh_proof()
        with self.assertRaisesRegex(ValueError,"call budget"):
            guard.validate("FULL")
        self.proof["budget"]["total_image_calls"]=3;self.refresh_proof()
        (self.app/"actors.json").write_text(json.dumps({"luna":{"session_id":"replacement","requested_model":"gpt-6-luna"}}))
        with self.assertRaisesRegex(ValueError,"role identity changed"):
            guard.validate("FULL")

    def test_valid_hash_cannot_hide_wrong_reference_order(self):
        p=self.jobs["FULL"]/"tool-packet.json";packet=json.loads(p.read_text());packet["referenced_image_paths"].reverse();p.write_text(json.dumps(packet))
        for row in self.proof["bound_files"]:
            if row["path"]==str(p.relative_to(self.app)):row["sha256"]=guard.sha(p)
        self.refresh_proof()
        with self.assertRaisesRegex(ValueError,"ordered references"):
            guard.validate("FULL")
