"""Guard pre-tool recovery without creating a second image attempt."""
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch
import tui_motion_dispatch as t

class TuiDispatchTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.app=self.root/'lab';self.base=self.app/'evidence/experiments/R024';self.job_id='POSE-R024-DASH-SW-A01';self.job=self.base/'attempts'/self.job_id
        self.job.mkdir(parents=True);self.addCleanup(patch.stopall)
        patch.object(t.p,'APP',self.app).start();patch.object(t.p,'ROOT',self.root).start();patch.object(t.p,'HOLD',self.root/'hold.json').start();patch.object(Path,'home',return_value=self.root).start()
        self.write(t.p.HOLD,{'active':True,'allowed_trial_jobs':{}});self.hold=t.p.HOLD.read_bytes()
        for p in [self.app/'tools/motion_production.py',self.base/'inputs/producer.py']:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'unit-collector-pin')
        self.write(self.base/'contracts/preflight-v1.json',{'status':'MODEL_TRIAL_ALLOWED','jobs':[self.job_id],'bound_files':[]})
        self.write(self.base/'preflight/astra-approval.json',{'preflight_sha256':t.p.sha(self.base/'contracts/preflight-v1.json')})
        self.write(self.job/'call-start.json',{'recorded_at_utc':'2026-12-04T08:48:14+00:00'})
        runtime=self.app/'runtime/R024';runtime.mkdir(parents=True)
        (runtime/(self.job_id+'-stderr.txt')).write_text('thread/resume failed: already has an active writer',encoding='utf-8')
        (runtime/(self.job_id+'-stdout.jsonl')).write_bytes(b'')
        log=self.root/('.codex/sessions/log-'+t.p.SESSION+'.jsonl');log.parent.mkdir(parents=True);self.log=log;self.events([])
        (self.job/'function-call.js').write_text('unit-verbatim-wrapper',encoding='utf-8')

    def write(self,p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v),encoding='utf-8')
    def events(self,rows):self.log.write_text(''.join(json.dumps(r)+'\n'for r in rows),encoding='utf-8')
    def image_event(self):return {'timestamp':'2026-12-04T08:50:00Z','payload':{'type':'custom_tool_call','call_id':'prior-image','input':'await tools.image_gen__imagegen(packet);'}}

    def test_recovery_retains_original_claim_and_close_restores_exact_hold(self):
        original=(self.job/'call-start.json').read_bytes();v=t.begin('R024',[self.job_id],self.job_id)
        self.assertEqual((self.job/'call-start.json').read_bytes(),original)
        self.assertTrue((self.job/'transport-recovery-A02.json').exists())
        self.assertIn(t.p.sha(self.job/'function-call.js'),v['prompts'][0]['prompt'])
        t.close(v['lease']);self.assertEqual(t.p.HOLD.read_bytes(),self.hold)

    def test_existing_image_start_blocks_recovery_even_without_raw(self):
        self.events([self.image_event()])
        with self.assertRaisesRegex(ValueError,'0-image-call'):t.begin('R024',[self.job_id],self.job_id)
        self.assertEqual(t.p.HOLD.read_bytes(),self.hold)
        self.assertFalse((self.job/'transport-recovery-A02.json').exists())

    def test_nonempty_cli_stream_is_not_a_proven_pre_turn_failure(self):
        (self.app/'runtime/R024'/(self.job_id+'-stdout.jsonl')).write_bytes(b'{"turn_started":true}')
        with self.assertRaisesRegex(ValueError,'pre-turn'):t.begin('R024',[self.job_id],self.job_id)
        self.assertEqual(t.p.HOLD.read_bytes(),self.hold)

    def test_more_than_two_or_duplicate_jobs_never_opens_hold(self):
        for ids in [[self.job_id]*2,['a','b','c']]:
            with self.assertRaises(ValueError):t.begin('R024',ids)
        self.assertEqual(t.p.HOLD.read_bytes(),self.hold)

    def test_invalid_round_or_unreviewed_job_writes_no_reservation_or_hold(self):
        for round_id,jobs in [('../R024',[self.job_id]),('R024',['../../foreign']),('R024',['POSE-R024-DASH-NE-A01'])]:
            with self.subTest(round_id=round_id,jobs=jobs),self.assertRaises(ValueError):t.begin(round_id,jobs)
            self.assertEqual(t.p.HOLD.read_bytes(),self.hold)
            self.assertFalse((self.job/'tui-send-reservation-A03.json').exists())
        self.assertFalse((self.app/'runtime/production-20261204').exists())

    def test_packet_precheck_failure_never_opens_lease(self):
        with patch.object(t.p,'validate',side_effect=ValueError('missing literal ref')):
            with self.assertRaisesRegex(ValueError,'literal'):t.begin('R024',[self.job_id])
        self.assertEqual(t.p.HOLD.read_bytes(),self.hold)
        self.assertFalse((self.job/'tui-send-reservation-A03.json').exists())
        self.assertFalse((self.app/'runtime/production-20261204').exists())

    def test_unrelated_health_and_preclaim_image_do_not_count(self):
        before=self.image_event();before['timestamp']='2026-12-04T08:00:00Z'
        self.events([before,{'timestamp':'2026-12-04T08:50:00Z','payload':{'type':'custom_tool_call','call_id':'health','input':'text({generation_calls:0});'}}])
        self.assertEqual(t.actual_calls_since(self.job),[])

    def test_recovery_cannot_reenter_with_different_batch_names_or_order(self):
        v=t.begin('R024',[self.job_id],self.job_id);hold=t.p.HOLD.read_bytes()
        for jobs in [[self.job_id,'NW'],['NW',self.job_id],[self.job_id]]:
            with self.assertRaises((ValueError,FileExistsError)):t.begin('R024',jobs,self.job_id)
            self.assertEqual(t.p.HOLD.read_bytes(),hold)
        self.assertTrue((self.job/'tui-send-reservation-A03.json').exists());t.close(v['lease'])

    def test_old_close_is_readonly_after_next_lease_starts(self):
        v=t.begin('R024',[self.job_id],self.job_id);t.close(v['lease'])
        other='POSE-R024-DASH-NW-A01';job=self.base/'attempts'/other;job.mkdir();(job/'function-call.js').write_bytes(b'next-wrapper')
        proof=self.base/'contracts/preflight-v1.json';data=t.p.read(proof);data['jobs'].append(other);self.write(proof,data)
        self.write(self.base/'preflight/astra-approval.json',{'preflight_sha256':t.p.sha(proof)})
        with patch.object(t.p,'validate',return_value=(job,{})):next_lease=t.begin('R024',[other])
        active=t.p.HOLD.read_bytes();again=t.close(v['lease']);self.assertEqual(t.p.HOLD.read_bytes(),active)
        self.assertEqual(again['jobs'],[self.job_id]);t.close(next_lease['lease'])

    def test_changed_active_hold_is_not_overwritten_on_close(self):
        v=t.begin('R024',[self.job_id],self.job_id);changed=t.p.read(t.p.HOLD);changed['external_change']='preserve';self.write(t.p.HOLD,changed);before=t.p.HOLD.read_bytes()
        with self.assertRaisesRegex(ValueError,'does not own'):t.close(v['lease'])
        self.assertEqual(t.p.HOLD.read_bytes(),before)

if __name__=='__main__':unittest.main()
