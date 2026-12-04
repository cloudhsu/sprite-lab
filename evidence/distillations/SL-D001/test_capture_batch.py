"""Regression checks for evidence crosswalk cardinality, not art or Skill quality."""
from pathlib import Path
from unittest.mock import patch
import importlib.util,json,tempfile,unittest

spec=importlib.util.spec_from_file_location('capture',Path(__file__).with_name('capture_batch.py'))
capture=importlib.util.module_from_spec(spec);spec.loader.exec_module(capture)

class EvidenceIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.here=self.root/'evidence/distillations/group';self.here.mkdir(parents=True)
        self.addCleanup(patch.stopall);patch.object(capture,'ROOT',self.root).start();patch.object(capture,'HERE',self.here).start()
        p=self.root/'source.json';p.write_text('{}')
        self.write(self.here/'case-notes.json',{'cases':[{'id':'ONE','sources':['source.json']}]})
        self.write(self.here/'SOURCES.json',{'sources':[{'path':'source.json','sha256':capture.sha(p.read_bytes())}]})
        c=self.root/'evidence/manual-review/one.json'
        self.write(c,{'source_case_id':'ONE','candidate_id':'C1','origin_kind':'FIELD_DISTILLED','observed_skills':{'confidence':'inferred'},'sanitization':{'raw_transcript_saved':False}})
        self.cross={'candidates':[{'source_case_id':'ONE','candidate_id':'C1','path':c.relative_to(self.root).as_posix(),'sha256':capture.sha(c.read_bytes())}]}
        self.write(self.here/'CROSSWALK.json',self.cross)
    def write(self,p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v),encoding='utf-8')
    def test_valid_one_to_one(self):self.assertEqual(capture.verify()['cases'],1)
    def test_duplicate_crosswalk_row_rejected(self):
        self.cross['candidates']*=2;self.write(self.here/'CROSSWALK.json',self.cross)
        with self.assertRaisesRegex(ValueError,'one row per case'):capture.verify()
    def test_omitted_or_extra_source_rejected(self):
        for rows in [[],[{'path':'source.json','sha256':capture.sha(b'{}')},{'path':'extra.json','sha256':'unused'}]]:
            self.write(self.here/'SOURCES.json',{'sources':rows})
            with self.assertRaisesRegex(ValueError,'source union'):capture.verify()
    def test_same_candidate_identity_for_two_cases_rejected(self):
        self.write(self.here/'case-notes.json',{'cases':[{'id':'ONE','sources':['source.json']},{'id':'TWO','sources':['source.json']}]})
        self.cross['candidates'].append({**self.cross['candidates'][0],'source_case_id':'TWO'})
        self.write(self.here/'CROSSWALK.json',self.cross)
        with self.assertRaisesRegex(ValueError,'Duplicate candidate'):capture.verify()

if __name__=='__main__':unittest.main()
