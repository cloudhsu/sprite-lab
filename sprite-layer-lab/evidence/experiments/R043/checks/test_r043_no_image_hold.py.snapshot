import importlib.util,json
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('r043_close_noimage',Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R043/close_no_image.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class NoImageHoldControls(unittest.TestCase):
    def before(self):return b'{\r\n  "active": true,\r\n  "allowed_trial_jobs": {"legacy": {"hash":"exact"}},\r\n  "completed_trial_jobs": ["OK"],\r\n  "no_image_trial_jobs": [\r\n    "OLD-NO-IMAGE"\r\n  ],\r\n  "note": "keep exact bytes"\r\n}\r\n'
    def test_only_noimage_list_changes_and_all_other_bytes_preserved(self):
        old=self.before();new=m.append_no_image_bytes(old,'NEW');self.assertEqual(new.replace(b',\r\n    "NEW"',b''),old);expected=json.loads(old);expected['no_image_trial_jobs'].append('NEW');self.assertEqual(json.loads(new),expected)
    def test_duplicate_or_already_classified_attempt_cannot_be_closed_twice(self):
        for job in ['OLD-NO-IMAGE','OK','legacy']:
            with self.assertRaises(ValueError):m.append_no_image_bytes(self.before(),job)
if __name__=='__main__':unittest.main()
