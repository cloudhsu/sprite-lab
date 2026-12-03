"""Test actual ID matching and duration boundaries with isolated transcript fixtures."""
from datetime import datetime, timezone
import hashlib
import io
from contextlib import redirect_stdout
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import measure_generation_timing as timing


class TimingEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.app=self.root/'lab'
        self.addCleanup(patch.stopall);patch.object(timing,'APP',self.app).start();patch.object(timing,'SESSION','unit-fixture').start();patch.object(Path,'home',return_value=self.root).start()
        self.job_id='POSE-R012-IDLE-W-A01';job=self.app/'evidence/experiments/R012/attempts'/self.job_id;job.mkdir(parents=True)
        self.write(job/'call-start.json',{'recorded_at_utc':'2026-12-03T00:00:40+00:00'})
        self.write(job/'inputs.json',{'action':'idle','direction':'W','source_cells':3,'selected_sources':[0,1,2,1]})
        raw=job/'raw.png';raw.write_bytes(b'UNIT_NONIMAGE_TIMING_FIXTURE');stamp=datetime(2026,12,3,0,2,0,tzinfo=timezone.utc).timestamp();os.utime(raw,(stamp,stamp))
        self.write(job/'gui-result.json',{'wrapper_call_id':'matched','raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest()})
        self.events=[self.event('custom_tool_call','matched','2026-12-03T00:01:00Z',input='const packet={}; await tools.image_gen__imagegen(packet); text("'+self.job_id+'");'),
                     self.event('custom_tool_call_output','unrelated','2026-12-03T00:09:00Z',output='not this call'),
                     self.event('custom_tool_call_output','matched','2026-12-03T00:01:50Z',output='fixture image result')]
        self.transcript=self.root/'.codex/sessions/unit-fixture.jsonl';self.flush()

    def write(self,path,data):
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data),encoding='utf-8')

    @staticmethod
    def event(kind,cid,stamp,**kw):
        return {'type':'response_item','timestamp':stamp,'payload':{'type':kind,'call_id':cid,**kw}}

    def flush(self,partial=''):
        self.transcript.parent.mkdir(parents=True,exist_ok=True)
        self.transcript.write_text(''.join(json.dumps(e)+'\n'for e in self.events)+partial,encoding='utf-8')

    def report(self,name):
        with redirect_stdout(io.StringIO()):timing.measure(name)
        return timing.read(self.app/f'evidence/measurements/GENERATION-TIMING-20261203/{name}.json')

    def test_three_distinct_time_boundaries_and_unrelated_output(self):
        r=self.report('TEST-A01');row=r['rows'][0]
        self.assertEqual(row['builtin_wrapper_elapsed_s'],50)
        self.assertEqual(row['dispatch_to_tool_result_s'],70)
        self.assertEqual(row['dispatch_to_raw_copy_proxy_s'],80)
        self.assertEqual(r['counts']['observed_builtin_image_calls'],1)
        self.assertEqual(r['counts']['raw_candidate_cells'],3)
        self.assertEqual(r['counts']['selected_exposures'],4)
        self.assertEqual(row['provider_inference_seconds'],'UNKNOWN_NOT_EXPOSED')

    def test_live_pending_job_has_no_final_duration(self):
        job_id='POSE-R013-IDLE-NW-A01';job=self.app/'evidence/experiments/R013/attempts'/job_id
        self.write(job/'call-start.json',{'recorded_at_utc':'2026-12-03T00:03:00Z'})
        self.write(job/'inputs.json',{'action':'idle','direction':'NW','source_cells':3,'selected_sources':[0,1,2,1]})
        self.events.append(self.event('custom_tool_call','running','2026-12-03T00:03:20Z',input='await tools.image_gen__imagegen(packet); text("'+job_id+'");'));self.flush(partial='{"unfinished":')
        r=self.report('TEST-A02');pending=next(x for x in r['rows']if x['job_id']==job_id)
        self.assertFalse(pending['raw_returned']);self.assertNotIn('builtin_wrapper_elapsed_s',pending)
        self.assertEqual(r['counts']['observed_builtin_image_calls'],2)
        self.assertEqual(r['timing_seconds']['builtin_wrapper']['samples'],1)

    def test_duplicate_observed_calls_rejected(self):
        self.events.append(self.event('custom_tool_call','duplicate','2026-12-03T00:01:10Z',input='await tools.image_gen__imagegen(packet);text("'+self.job_id+'");'));self.flush()
        with self.assertRaisesRegex(ValueError,'exactly one'):self.report('TEST-A03')
        self.assertFalse((self.app/'viewer/generation-metrics.json').exists())

    def test_completed_tool_without_collected_artifact_still_counts_time(self):
        job=self.app/'evidence/experiments/R012/attempts'/self.job_id
        (job/'gui-result.json').unlink()
        r=self.report('TEST-NO-RAW');row=r['rows'][0]
        self.assertEqual(row['state'],'TOOL_RETURNED_NO_RAW_COLLECTED')
        self.assertEqual(r['timing_seconds']['builtin_wrapper']['samples'],1)
        self.assertEqual(r['timing_seconds']['builtin_wrapper']['total_s'],50)
        self.assertEqual(r['counts']['raw_atlases'],0)
        self.assertEqual(r['counts']['tool_returned_without_raw'],1)
        self.assertEqual(r['counts']['declared_candidate_slots_in_returned_sheets'],0)
        self.assertEqual(row['exported_native_cells'],0)

    def test_sheet_return_is_separate_from_exported_cells(self):
        r=self.report('TEST-NOT-EXPORTED')
        self.assertEqual(r['counts']['raw_candidate_cells'],3)
        self.assertEqual(r['counts']['exported_native_cells'],0)
        self.write(self.app/'evidence/experiments/R012/exports/idle/W/receipt.json',{'fixture':'export complete'})
        r=self.report('TEST-EXPORTED')
        self.assertEqual(r['counts']['exported_native_cells'],3)

    def test_collected_raw_rejects_receipt_id_mismatch_without_fallback(self):
        job=self.app/'evidence/experiments/R012/attempts'/self.job_id
        meta=timing.read(job/'gui-result.json');meta['wrapper_call_id']='wrong-id'
        self.write(job/'gui-result.json',meta)
        with self.assertRaisesRegex(ValueError,'recorded wrapper_call_id'):self.report('TEST-WRONG-ID')
        self.assertFalse((self.app/'viewer/generation-metrics.json').exists())

    def test_collected_raw_rejects_missing_matching_return_event(self):
        self.events=[e for e in self.events if not(e['payload']['type']=='custom_tool_call_output'and e['payload']['call_id']=='matched')];self.flush()
        with self.assertRaisesRegex(ValueError,'no matching tool return'):self.report('TEST-NO-RETURN')
        self.assertFalse((self.app/'viewer/generation-metrics.json').exists())

    def test_snapshot_never_overwritten(self):
        self.report('TEST-A04')
        with self.assertRaises(FileExistsError):self.report('TEST-A04')


if __name__=='__main__':unittest.main()
