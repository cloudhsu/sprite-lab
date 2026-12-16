from pathlib import Path
import sys
import tempfile
import json
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import reference_context_trial as trial
import io
from contextlib import redirect_stdout


class RepeatGuardTests(unittest.TestCase):
    def fixture(self,base,job_id):
        job=base/'attempts'/job_id;job.mkdir(parents=True);proof=base/'preflight.json';proof.write_text('{}')
        (job/'tool-packet.json').write_text(json.dumps({'prompt':'exact pixel style\nunchanged','referenced_image_paths':['fixed'],'transparent_background':True}))
        (job/'function-call-v2.js').write_text('{}')
        hold=base/'hold.json';hold.write_text(json.dumps({'active':True,'allowed_trial_jobs':{job_id:{'preflight':'../sprite-pixel-lab/research/experiments/R011/preflight.json','preflight_sha256':trial.sha(proof)}}}))
        (base/'checks').mkdir();(base/'checks/lease.json').write_text(json.dumps({'leased_sha256':trial.sha(hold)}));return job,hold

    def test_consume_claim_is_one_use(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job_id=trial.JOBS[0];job,hold=self.fixture(base,job_id)
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                trial.consume(job_id)
                with self.assertRaises(FileExistsError):trial.consume(job_id)

    def test_prior_failure_stops_second_without_claim(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[1]);prior=base/'attempts'/trial.JOBS[0];prior.mkdir();(prior/'tool-result.json').write_text('{"error":"tool failed"}')
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                with self.assertRaisesRegex(ValueError,'Prior job failed'):trial.consume(trial.JOBS[1])
            self.assertFalse((job/'dispatch-claim.json').exists())

    def test_prior_pending_stops_second_without_claim(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[1])
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                with self.assertRaisesRegex(ValueError,'not successfully collected'):trial.consume(trial.JOBS[1])
            self.assertFalse((job/'dispatch-claim.json').exists())

    def test_other_hold_field_change_blocks_before_claim(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[0]);h=json.loads(hold.read_bytes());h['unrelated_field']='changed';hold.write_text(json.dumps(h))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                with self.assertRaisesRegex(ValueError,'Leased hold changed'):trial.consume(trial.JOBS[0])
            self.assertFalse((job/'dispatch-claim.json').exists())

    def test_verified_collected_first_job_allows_second(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[1]);prior=base/'attempts'/trial.JOBS[0];prior.mkdir();(prior/'raw.png').write_bytes(b'fixture raw bytes');digest=trial.sha(prior/'raw.png');(prior/'gui-result.json').write_text(json.dumps({'job_id':trial.JOBS[0],'image_calls':1,'byte_identical_copy':True,'raw_sha256':digest,'source_sha256':digest}))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):trial.consume(trial.JOBS[1])
            self.assertTrue((job/'dispatch-claim.json').exists())

    def test_original_hold_bytes_are_restored(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();checks=base/'checks';checks.mkdir();hold=base/'hold.json';original=b'{"active":true,"keep":"exact bytes"}\r\n';backup=checks/'hold-original.json';backup.write_bytes(original);hold.write_text('{"active":true,"lease":true}')
            (checks/'lease.json').write_text(json.dumps({'baseline_sha256':trial.sha(backup),'leased_sha256':trial.sha(hold)}))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold):trial.close()
            self.assertEqual(hold.read_bytes(),original)

    def test_changed_hold_backup_cannot_overwrite_current(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();checks=base/'checks';checks.mkdir();hold=base/'hold.json';hold.write_text('{"active":true}');before=hold.read_bytes();(checks/'hold-original.json').write_text('{"active":false}')
            (checks/'lease.json').write_text(json.dumps({'baseline_sha256':'not-the-backup','leased_sha256':trial.sha(hold)}))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold):
                with self.assertRaisesRegex(ValueError,'Hold changed'):trial.close()
            self.assertEqual(hold.read_bytes(),before)

    def test_packet_returns_verified_object_without_transcription(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve(); job_id=trial.JOBS[0]; job,hold=self.fixture(base,job_id)
            expected=json.loads((job/'tool-packet.json').read_bytes())
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,expected)):
                trial.consume(job_id)
                output=io.StringIO()
                with redirect_stdout(output): trial.packet(job_id)
            actual=json.loads(output.getvalue())
            self.assertEqual(actual['packet'],expected)
            self.assertEqual(actual['packet_sha256'],trial.sha(job/'tool-packet.json'))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,expected)):
                with self.assertRaises(FileExistsError): trial.packet(job_id)

    def test_packet_rejects_file_changed_after_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve(); job_id=trial.JOBS[0]; job,hold=self.fixture(base,job_id)
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                trial.consume(job_id); (job/'tool-packet.json').write_text('changed')
                with self.assertRaisesRegex(ValueError,'Changed dispatch claim'): trial.packet(job_id)

    def test_packet_rechecks_entire_hold_after_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve(); job_id=trial.JOBS[0]; job,hold=self.fixture(base,job_id)
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                trial.consume(job_id); h=json.loads(hold.read_bytes()); h['other']='changed'; hold.write_text(json.dumps(h))
                with self.assertRaisesRegex(ValueError,'Leased hold changed'): trial.packet(job_id)

    def test_third_job_requires_both_previous_collected(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[2])
            prior=base/'attempts'/trial.JOBS[0];prior.mkdir();(prior/'raw.png').write_bytes(b'first')
            digest=trial.sha(prior/'raw.png');(prior/'gui-result.json').write_text(json.dumps({'job_id':trial.JOBS[0],'image_calls':1,'byte_identical_copy':True,'raw_sha256':digest,'source_sha256':digest}))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):
                with self.assertRaisesRegex(ValueError,'not successfully collected'):trial.consume(trial.JOBS[2])
            self.assertFalse((job/'dispatch-claim.json').exists())

    def test_fourth_job_allowed_only_after_all_three(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp).resolve();job,hold=self.fixture(base,trial.JOBS[3])
            for prior_id in trial.JOBS[:3]:
                prior=base/'attempts'/prior_id;prior.mkdir();(prior/'raw.png').write_bytes(prior_id.encode())
                digest=trial.sha(prior/'raw.png');(prior/'gui-result.json').write_text(json.dumps({'job_id':prior_id,'image_calls':1,'byte_identical_copy':True,'raw_sha256':digest,'source_sha256':digest}))
            with patch.object(trial,'BASE',base),patch.object(trial,'HOLD',hold),patch.object(trial,'verify',return_value=(job,{})):trial.consume(trial.JOBS[3])
            self.assertTrue((job/'dispatch-claim.json').exists())


if __name__=='__main__':unittest.main()
