"""Lease regression operates only on temporary fixtures; never real hold."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

LAB=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('face_guard',LAB/'tools/face_trial_v2.py')
guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)

class FaceLeaseTests(unittest.TestCase):
    def test_open_close_reopen_cannot_reactivate_consumed_allowance(self):
        with tempfile.TemporaryDirectory(dir=LAB/'runtime') as tmp:
            base=Path(tmp);hold=base/'live-hold.json'
            self.assertTrue(base.resolve().is_relative_to((LAB/'runtime').resolve()))
            raw=b'{"active":true,"allowed_trial_jobs":{}}\n';hold.write_bytes(raw)
            (base/'inputs').mkdir();(base/'checks').mkdir()
            (base/'inputs/generation-hold-original.json.snapshot').write_bytes(raw)
            (base/'checks/calibration.json').write_text('{"status":"PASS"}')
            (base/'preflight.json').write_text('{}')
            with patch.object(guard,'BASE',base),patch.object(guard,'HOLD',hold),patch.object(guard,'verify',return_value={}):
                guard.open_lease();self.assertNotEqual(hold.read_bytes(),raw)
                guard.close();self.assertEqual(hold.read_bytes(),raw)
                with self.assertRaises(ValueError):guard.open_lease()
                self.assertEqual(hold.read_bytes(),raw)

    def test_existing_intent_prevents_any_hold_write(self):
        with tempfile.TemporaryDirectory(dir=LAB/'runtime') as tmp:
            base=Path(tmp);self.assertTrue(base.resolve().is_relative_to((LAB/'runtime').resolve()))
            hold=base/'live-hold.json';hold.write_bytes(b'protected')
            (base/'checks').mkdir();(base/'checks/lease-intent.json').write_text('{}')
            with patch.object(guard,'BASE',base),patch.object(guard,'HOLD',hold),patch.object(guard,'verify',return_value={}):
                with self.assertRaises(ValueError):guard.open_lease()
            self.assertEqual(hold.read_bytes(),b'protected')

if __name__=='__main__':unittest.main()
