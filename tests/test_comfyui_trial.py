from pathlib import Path
import asyncio
import hashlib
import importlib.util
import json
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('comfy_trial',ROOT/'sprite-comfyui-lab/research/experiments/R003/run_trial_v2.py')
trial=importlib.util.module_from_spec(spec);spec.loader.exec_module(trial)

class ComfyTrialTests(unittest.TestCase):
    def setUp(self):
        self.temp_root=(ROOT/'sprite-comfyui-lab/runtime/R003/unit-tests').resolve()
        if not self.temp_root.is_relative_to(ROOT.resolve()):raise ValueError('Test temporary root escaped workspace')
        self.temp_root.mkdir(parents=True,exist_ok=True)

    def test_changed_json_rejected(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as folder:
            path=Path(folder)/'api.json';path.write_bytes(b'{"seed":42}')
            digest=hashlib.sha256(path.read_bytes()).hexdigest();path.write_bytes(b'{"seed":43}')
            with self.assertRaises(ValueError):trial.load_bound_json(path,digest)

    def test_frozen_payload_does_not_follow_later_file_change(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as folder:
            path=Path(folder)/'api.json';path.write_bytes(b'{"seed":42}')
            frozen=trial.load_bound_json(path,hashlib.sha256(path.read_bytes()).hexdigest());path.write_bytes(b'{"seed":43}')
            self.assertEqual(frozen,{'seed':42})

    def test_foreign_sampler_event_does_not_count(self):
        self.assertFalse(trial.is_own_sampler_event({'type':'executing','data':{'prompt_id':'other','node':'3'}},'mine'))
        self.assertTrue(trial.is_own_sampler_event({'type':'executing','data':{'prompt_id':'mine','node':'3'}},'mine'))

    def test_cleanup_targets_only_given_uuid(self):
        calls=[]
        class Session:
            async def post(self,url,json):calls.append((url,json))
        asyncio.run(trial.interrupt_owned(Session(),'owned-id'))
        self.assertEqual(calls,[(trial.SERVER+'/interrupt',{'prompt_id':'owned-id'}),(trial.SERVER+'/queue',{'delete':['owned-id']})])

if __name__=='__main__':unittest.main()
