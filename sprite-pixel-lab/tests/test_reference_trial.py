import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC=importlib.util.spec_from_file_location('reference_trial',Path(__file__).resolve().parents[1]/'tools/reference_trial.py')
TRIAL=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(TRIAL)


class ReferenceTrialTests(unittest.TestCase):
    def row(self,p):return {'type':'response_item','payload':p}

    def fixture(self,result,terminal=True):
        rows=[self.row({'type':'custom_tool_call','call_id':'exec-1','input':'exact wrapper'}),
              self.row({'type':'custom_tool_call_output','call_id':'exec-1','output':[{'type':'input_text','text':'Script running with cell ID test:1'}]}),
              self.row({'type':'function_call','call_id':'wait-other','name':'wait','arguments':json.dumps({'cell_id':'other:1'})}),
              self.row({'type':'function_call_output','call_id':'wait-other','output':'Script completed\n'+json.dumps({**result,'output_hint':'wrong artifact'})})]
        if terminal:
            rows.extend([self.row({'type':'function_call','call_id':'wait-1','name':'wait','arguments':json.dumps({'cell_id':'test:1'})}),
                         self.row({'type':'function_call_output','call_id':'wait-1','output':[{'type':'input_text','text':'Script completed'}, {'type':'input_text','text':json.dumps(result)}]})])
        return rows

    def test_yield_then_matching_wait_result(self):
        result={'job_id':'job','image_tool_elapsed_ms':12345,'output_hint':'exact artifact'}
        found,call,chain=TRIAL.parse_chain(self.fixture(result),'exact wrapper','job')
        self.assertEqual(found,result);self.assertEqual(call,'exec-1');self.assertEqual(chain,['exec-1','wait-1'])

    def test_other_cell_cannot_complete_pending_call(self):
        with self.assertRaisesRegex(ValueError,'terminal completion'):
            TRIAL.parse_chain(self.fixture({'job_id':'job','image_tool_elapsed_ms':5},False),'exact wrapper','job')

    def test_terminal_tool_error_retained(self):
        error={'job_id':'job','image_tool_elapsed_ms':4,'error':'tool rejected'}
        found,_,_=TRIAL.parse_chain(self.fixture(error),'exact wrapper','job');self.assertEqual(found,error)

    def test_claim_is_exclusive(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp);job=base/'job';job.mkdir()
            for name in ['tool-packet.json','function-call-v2.js']:(job/name).write_text('{}')
            (base/'preflight-v2.json').write_text('{}')
            with patch.object(TRIAL,'BASE',base),patch.object(TRIAL,'verify',return_value=(job,{})):
                TRIAL.claim('job')
                with self.assertRaises(FileExistsError):TRIAL.claim('job')

    def test_mutated_hold_backup_never_restored(self):
        with tempfile.TemporaryDirectory()as tmp:
            base=Path(tmp);checks=base/'checks';checks.mkdir();hold=base/'hold.json';hold.write_text('{"active":true}')
            (checks/'hold-original.json').write_text('tampered')
            (checks/'lease.json').write_text(json.dumps({'leased_sha256':TRIAL.sha(hold),'baseline_sha256':'expected'}))
            before=hold.read_bytes()
            with patch.object(TRIAL,'BASE',base),patch.object(TRIAL,'HOLD',hold):
                with self.assertRaisesRegex(ValueError,'backup changed'):TRIAL.close()
            self.assertEqual(hold.read_bytes(),before)


if __name__=='__main__':unittest.main()
