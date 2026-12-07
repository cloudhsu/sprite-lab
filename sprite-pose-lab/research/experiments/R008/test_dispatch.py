"""Standard unittest controls for allowance/hash/once-only/destination guards."""
from pathlib import Path
import hashlib
import json
import tempfile
import unittest

from dispatch import JOBS, validate


class DispatchControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='pose-r008-guard-')
        self.root = Path(self.temp.name).resolve()
        self.assertEqual(self.root.parent, Path(tempfile.gettempdir()).resolve())
        self.base = self.root/'sprite-pose-lab/evidence/experiments/R008'
        self.job = self.base/'attempts'/JOBS['SW']
        self.job.mkdir(parents=True)
        self.hold_path = self.root/'sprite-layer-lab/runtime/generation-hold.json'
        self.hold_path.parent.mkdir(parents=True)
        refs = []
        for index in range(3):
            path = self.base/f'inputs/fixture-{index}.png'
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b'NON_IMAGE_UNIT_FIXTURE_ONLY_'+str(index).encode())
            refs.append({'path': str(path), 'sha256': self.sha(path)})
        self.write(self.job/'tool-packet.json', {'prompt':'fixture prompt', 'transparent_background':True, 'referenced_image_paths':[r['path'] for r in refs]})
        self.write(self.job/'inputs.json', {'references':refs, 'output_path':str(self.job/'raw.png')})
        (self.job/'prompt.txt').write_text('fixture prompt\n',encoding='utf-8')
        self.proof = self.base/'contracts/preflight-v1.json'
        files = [p for p in self.base.rglob('*') if p.is_file()]
        self.write(self.proof, {'status':'MODEL_TRIAL_ALLOWED', 'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0}, 'bound_files':[{'path':p.relative_to(self.root).as_posix(),'sha256':self.sha(p)} for p in files]})
        self.hold = {'active':True,'allowed_trial_jobs':{JOBS['SW']:{'preflight':'../sprite-pose-lab/evidence/experiments/R008/contracts/preflight-v1.json','preflight_sha256':self.sha(self.proof)}},'completed_trial_jobs':[],'no_image_trial_jobs':[]}
        self.write(self.hold_path,self.hold)

    def tearDown(self):
        self.assertEqual(self.root.parent, Path(tempfile.gettempdir()).resolve())
        self.assertTrue(self.root.name.startswith('pose-r008-guard-'))
        self.temp.cleanup()

    @staticmethod
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def write(path,value):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value),encoding='utf-8')

    def run_guard(self):
        return validate('SW',self.base,self.root)

    def test_valid_guard_does_not_claim_or_call(self):
        packet,job=self.run_guard()
        self.assertTrue(packet['transparent_background'])
        self.assertFalse((job/'call-start.json').exists())

    def test_missing_allowance_rejected(self):
        self.hold['allowed_trial_jobs'].clear()
        self.write(self.hold_path,self.hold)
        with self.assertRaises(ValueError): self.run_guard()

    def test_changed_reference_rejected(self):
        (self.base/'inputs/fixture-0.png').write_bytes(b'changed')
        with self.assertRaises(ValueError): self.run_guard()

    def test_packet_destination_tamper_rejected(self):
        path=self.job/'inputs.json'
        value=json.loads(path.read_text())
        value['output_path']=str(self.root/'unrelated.png')
        self.write(path,value)
        with self.assertRaises(ValueError): self.run_guard()

    def test_existing_claim_rejected(self):
        (self.job/'call-start.json').write_text('{}')
        with self.assertRaises(ValueError): self.run_guard()

    def test_existing_raw_rejected(self):
        (self.job/'raw.png').write_bytes(b'fixture already returned')
        with self.assertRaises(ValueError): self.run_guard()

    def test_inactive_parent_hold_rejected(self):
        self.hold['active']=False
        self.write(self.hold_path,self.hold)
        with self.assertRaises(ValueError): self.run_guard()

    def test_closed_job_rejected(self):
        self.hold['completed_trial_jobs']=[JOBS['SW']]
        self.write(self.hold_path,self.hold)
        with self.assertRaises(ValueError): self.run_guard()


if __name__=='__main__':
    unittest.main()
