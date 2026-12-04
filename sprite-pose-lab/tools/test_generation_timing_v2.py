"""Prove zero-image exclusions are reviewed and byte-bound, never heuristic."""
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
import tempfile
import unittest
import measure_generation_timing_v2 as timing

class V2ClassificationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.addCleanup(patch.stopall)
        self.root=Path(self.temp.name);self.app=self.root/'lab';patch.object(timing,'APP',self.app).start();patch.object(timing,'SESSION','fixture-v2').start();patch.object(Path,'home',return_value=self.root).start()
        job_id='POSE-R024-DASH-SW-A01';self.job_id=job_id;job=self.app/'evidence/experiments/R024/attempts'/job_id;job.mkdir(parents=True)
        self.write(job/'call-start.json',{'recorded_at_utc':'2026-12-04T08:00:00Z'});self.write(job/'inputs.json',{'action':'dash','direction':'SW','source_cells':5,'selected_sources':[0,1,2,3,4]})
        raw=job/'raw.png';raw.write_bytes(b'UNIT_FIXTURE_NOT_IMAGE');os.utime(raw,(1796371500,1796371500));self.write(job/'gui-result.json',{'wrapper_call_id':'actual','raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest()})
        self.badcode='const job_id="'+job_id+'";if(loader_failed){text({image_calls:0});exit();} await tools.image_gen__imagegen(packet);'
        self.badoutput={'type':'custom_tool_call_output','call_id':'preimage','output':[{'type':'input_text','text':'{"image_calls":0,"error":"loader failed"}'}]}
        self.events=[self.event('2026-12-04T08:00:10Z',{'type':'custom_tool_call','call_id':'preimage','input':self.badcode}),self.event('2026-12-04T08:00:16Z',self.badoutput),self.event('2026-12-04T08:01:00Z',{'type':'custom_tool_call','call_id':'actual','input':'const packet={};await tools.image_gen__imagegen(packet);text({job_id:"'+job_id+'"});'}),self.event('2026-12-04T08:01:50Z',{'type':'custom_tool_call_output','call_id':'actual','output':'unit result'})]
        self.log=self.root/'.codex/sessions/fixture-v2.jsonl';self.flush()
        self.registry=self.app/'evidence/measurements/WRAPPER-CALL-EXCLUSIONS.json'
        self.classification={'status':'ASTRA_REVIEWED_PREIMAGE_ONLY','image_calls':0,'input_sha256':hashlib.sha256(self.badcode.encode()).hexdigest(),'output_sha256':hashlib.sha256(json.dumps(self.badoutput,ensure_ascii=False,sort_keys=True).encode()).hexdigest()}
    def write(self,p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v),encoding='utf-8')
    def event(self,t,p):return {'type':'response_item','timestamp':t,'payload':p}
    def flush(self):self.log.parent.mkdir(parents=True,exist_ok=True);self.log.write_text(''.join(json.dumps(e)+'\n'for e in self.events),encoding='utf-8')
    def report(self):
        with redirect_stdout(io.StringIO()):timing.measure('UNIT-A01')
        return timing.read(self.app/'evidence/measurements/GENERATION-TIMING-20261203/UNIT-A01.json')
    def test_exact_reviewed_preimage_failure_is_separate_from_actual_tool_seconds(self):
        self.write(self.registry,{'entries':{'preimage':self.classification}});r=self.report()
        self.assertEqual(r['counts']['observed_builtin_image_calls'],1);self.assertEqual(r['counts']['preimage_wrapper_failures'],1)
        self.assertEqual(r['timing_seconds']['builtin_wrapper']['total_s'],50);self.assertEqual(r['rows'][0]['wrapper_call_id'],'actual')
    def test_zero_report_alone_does_not_automatically_exclude(self):
        with self.assertRaisesRegex(ValueError,'exactly one'):self.report()
    def test_input_hash_change_blocks_refresh(self):
        self.write(self.registry,{'entries':{'preimage':self.classification}});self.events[0]['payload']['input']+='changed';self.flush()
        with self.assertRaisesRegex(ValueError,'evidence changed'):self.report()
    def test_unreviewed_entry_cannot_exclude(self):
        self.classification['status']='PENDING_REVIEW';self.write(self.registry,{'entries':{'preimage':self.classification}})
        with self.assertRaisesRegex(ValueError,'Unreviewed'):self.report()

    def test_failed_loader_only_job_is_terminal_not_running_or_image_sample(self):
        job=self.app/'evidence/experiments/R024/attempts'/self.job_id
        (job/'raw.png').unlink();(job/'gui-result.json').unlink()
        self.events=self.events[:2];self.flush()
        self.write(self.registry,{'entries':{'preimage':self.classification}})
        r=self.report()
        self.assertEqual(r['rows'][0]['state'],'PREIMAGE_FAILED_NO_IMAGE_CALL')
        self.assertEqual(r['counts']['preimage_only_jobs_without_image_call'],1)
        self.assertEqual(r['counts']['pending_claims_without_raw'],0)
        self.assertEqual(r['counts']['observed_builtin_image_calls'],0)
        self.assertEqual(r['timing_seconds']['builtin_wrapper']['samples'],0)

if __name__=='__main__':unittest.main()
