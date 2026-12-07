"""Standard controls around bounded original-role dispatch; no model calls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import motion_production as production


class MotionDispatchTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.app=self.root/'sprite-pose-lab'
        self.base=self.app/'evidence/experiments/R012';self.job_id='POSE-R012-ATK02-NW-A01';self.job=self.base/'attempts'/self.job_id
        self.job.mkdir(parents=True);self.hold=self.root/'sprite-layer-lab/runtime/generation-hold.json'
        self.addCleanup(patch.stopall)
        patch.object(production,'ROOT',self.root).start();patch.object(production,'APP',self.app).start();patch.object(production,'HOLD',self.hold).start()
        refs=[]
        for i in range(3):
            p=self.base/f'inputs/ref{i}.png';p.parent.mkdir(exist_ok=True);p.write_bytes(b'UNIT_FIXTURE_NOT_IMAGE'+str(i).encode());refs.append({'path':str(p),'sha256':production.sha(p)})
        self.write(self.job/'tool-packet.json',{'prompt':'fixture','transparent_background':True,'referenced_image_paths':[r['path']for r in refs]})
        self.write(self.job/'inputs.json',{'references':refs,'output_path':str(self.job/'raw.png')})
        (self.job/'prompt.txt').write_text('fixture\n',encoding='utf-8');self.refresh()

    def write(self,path,value):
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value),encoding='utf-8')

    def refresh(self):
        proof=self.base/'contracts/preflight-v1.json'
        files=[p for p in self.base.rglob('*')if p.is_file()and p!=proof]
        self.write(proof,{'status':'MODEL_TRIAL_ALLOWED','jobs':[self.job_id],'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},
                          'bound_files':[{'path':p.relative_to(self.root).as_posix(),'sha256':production.sha(p)}for p in files]})
        self.write(self.hold,{'active':True,'allowed_trial_jobs':{self.job_id:{'preflight':'../sprite-pose-lab/'+proof.relative_to(self.app).as_posix(),'preflight_sha256':production.sha(proof)}}})

    def test_valid_readonly_guard(self):
        job,packet=production.validate(self.base,self.job_id)
        self.assertEqual(job,self.job);self.assertTrue(packet['transparent_background']);self.assertFalse((job/'call-start.json').exists())

    def test_hash_mutation_rejected(self):
        (self.job/'prompt.txt').write_text('mutated',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'Bound file'):production.validate(self.base,self.job_id)

    def test_held_without_exact_allowance(self):
        self.write(self.hold,{'active':True,'allowed_trial_jobs':{}})
        with self.assertRaisesRegex(ValueError,'allowance'):production.validate(self.base,self.job_id)

    def test_claim_prevents_duplicate_even_with_refreshed_hashes(self):
        self.write(self.job/'call-start.json',{'claimed':True});self.refresh()
        with self.assertRaisesRegex(ValueError,'already claimed'):production.validate(self.base,self.job_id)

    def test_output_destination_escape_rejected(self):
        inputs=production.read(self.job/'inputs.json');inputs['output_path']=str(self.root/'foreign.png');self.write(self.job/'inputs.json',inputs);self.refresh()
        with self.assertRaisesRegex(ValueError,'destination'):production.validate(self.base,self.job_id)

    def test_reference_outside_round_rejected(self):
        outside=self.root/'outside.png';outside.write_bytes(b'foreign');inputs=production.read(self.job/'inputs.json');packet=production.read(self.job/'tool-packet.json')
        inputs['references'][0]={'path':str(outside),'sha256':production.sha(outside)};packet['referenced_image_paths'][0]=str(outside)
        self.write(self.job/'inputs.json',inputs);self.write(self.job/'tool-packet.json',packet);self.refresh()
        with self.assertRaisesRegex(ValueError,'ref hash'):production.validate(self.base,self.job_id)

    def test_prompt_mismatch_rejected_after_review_binding(self):
        (self.job/'prompt.txt').write_text('different',encoding='utf-8');self.refresh()
        with self.assertRaisesRegex(ValueError,'Prompt'):production.validate(self.base,self.job_id)

    def test_missing_literal_ref_is_rejected_even_when_legacy_translation_has_bytes(self):
        missing=self.root/'removed-evidence/ref.png'
        inputs=production.read(self.job/'inputs.json');packet=production.read(self.job/'tool-packet.json')
        real=Path(inputs['references'][0]['path']);inputs['references'][0]['path']=str(missing);packet['referenced_image_paths'][0]=str(missing)
        self.write(self.job/'inputs.json',inputs);self.write(self.job/'tool-packet.json',packet);self.refresh()
        original=production.relocate
        with patch.object(production,'relocate',side_effect=lambda value:real if value==missing else original(value)):
            with self.assertRaisesRegex(ValueError,'literal reference'):production.validate(self.base,self.job_id)
        self.assertFalse((self.job/'call-start.json').exists())


if __name__=='__main__':unittest.main()
