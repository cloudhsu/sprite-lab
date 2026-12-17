"""Recovery version retains lease regressions and exact RGB mask support."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
import numpy as np
LAB=Path(__file__).resolve().parents[1];BASE=LAB/'research/experiments/R004'
spec=importlib.util.spec_from_file_location('face_guard_v3',LAB/'tools/face_trial_v3.py')
guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
class FaceRecoveryTests(unittest.TestCase):
    def test_identical_mask_support_and_graph_only_encoding_changes(self):
        for size in ['full','head']:
            old=np.array(Image.open(BASE/'inputs'/('mask-'+size+'.png')))
            new=np.array(Image.open(BASE/'mask-reader-probe'/('rgb-mask-'+size+'.png')))
            self.assertEqual(new.shape,(*old.shape,3))
            for c in range(3):self.assertTrue(np.array_equal(old,new[:,:,c]))
        for folder in (BASE/'comfy-v3').iterdir():
            if not folder.is_dir():continue
            old=json.loads((BASE/'comfy'/folder.name/'api.json').read_bytes());new=json.loads((folder/'api.json').read_bytes())
            new['3']['inputs']['image']=new['3']['inputs']['image'].replace('-RGB.png','.png')
            new['6']['inputs']['filename_prefix']=new['6']['inputs']['filename_prefix'].removesuffix('-V3')
            self.assertEqual(old,new)
    def test_consumed_lease_cannot_reopen(self):
        with tempfile.TemporaryDirectory(dir=LAB/'runtime') as tmp:
            base=Path(tmp);self.assertTrue(base.resolve().is_relative_to((LAB/'runtime').resolve()))
            hold=base/'live-hold.json';raw=b'{"active":true,"allowed_trial_jobs":{}}\n';hold.write_bytes(raw)
            (base/'inputs').mkdir();(base/'checks').mkdir();(base/'inputs/generation-hold-original.json.snapshot').write_bytes(raw)
            (base/'checks/calibration-v3.json').write_text('{"status":"PASS"}');(base/'preflight-v3.json').write_text('{}')
            with patch.object(guard,'BASE',base),patch.object(guard,'HOLD',hold),patch.object(guard,'verify',return_value={}):
                guard.open_lease();guard.close()
                with self.assertRaises(ValueError):guard.open_lease()
                self.assertEqual(hold.read_bytes(),raw)
if __name__=='__main__':unittest.main()
