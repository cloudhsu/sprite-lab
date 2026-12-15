import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT=Path(__file__).resolve().parents[1]/'sprite-pose-lab/research/experiments/R040/run_batch-v2.py'
SPEC=importlib.util.spec_from_file_location('pose_model_batch',SCRIPT)
RUN=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUN)


class PoseBatchGuards(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.here=self.base/'experiment';self.here.mkdir()
        self.hold=self.base/'hold.json';self.hold.write_bytes(b'{"active":true,"allowed_trial_jobs":{}}\n')
        self.before=self.hold.read_bytes()
        self.key=self.base/'key.txt';self.key.write_text('sk-'+'synthetic_unittest_only_123456789')
        self.python=self.base/'python.exe';self.cli=self.base/'image_gen.py'
        self.packet={'invocation_budget':12,'parent_hold_path':str(self.hold),'parent_hold_sha256':RUN.sha(self.hold),
            'credential_file':str(self.key),'python':str(self.python),'cli':str(self.cli),'bound_inputs':[],'jobs':[]}
        for i in range(12):
            folder=self.here/'attempts'/f'JOB{i}';folder.mkdir(parents=True)
            self.packet['jobs'].append({'job_id':f'JOB{i}','folder':str(folder),'model':'gpt-image-2.6-sunburst',
                'case':'case','replicate':i,'command':[str(self.python),'-B','-X','utf8',str(self.cli),'edit','--out',str(folder/'raw.png')]})
        (self.here/'reviews').mkdir()

    def freeze(self):
        (self.here/'packet-v2.json').write_text(json.dumps(self.packet))
        (self.here/'reviews/preflight.json').write_text(json.dumps({'status':'APPROVED','packet_sha256':RUN.sha(self.here/'packet-v2.json')}))

    def invoke(self):
        with patch.object(RUN,'HERE',self.here),patch.object(RUN,'ROOT',self.base):RUN.run()

    def test_wrong_review_stops_before_key(self):
        self.freeze();(self.here/'packet-v2.json').write_text('{}')
        with patch.object(RUN.subprocess,'run') as child:
            with self.assertRaises(ValueError):self.invoke()
        child.assert_not_called();self.assertFalse((self.here/'batch-claim.json').exists())

    def test_existing_raw_is_never_overwritten(self):
        raw=Path(self.packet['jobs'][0]['folder'])/'raw.png';raw.write_bytes(b'author-candidate')
        self.freeze()
        with self.assertRaises(FileExistsError):self.invoke()
        self.assertEqual(raw.read_bytes(),b'author-candidate');self.assertEqual(self.hold.read_bytes(),self.before)

    def test_unknown_model_stops_before_claim(self):
        self.packet['jobs'][0]['model']='unreviewed';self.freeze()
        with self.assertRaises(ValueError):self.invoke()
        self.assertFalse((self.here/'batch-claim.json').exists())

    def test_timeout_stops_once_and_restores_hold(self):
        self.freeze()
        with patch.object(RUN.subprocess,'run',side_effect=subprocess.TimeoutExpired('imagegen',300)) as child:
            self.invoke()
        self.assertEqual(child.call_count,1)
        result=json.loads((self.here/'batch-result.json').read_bytes())
        self.assertEqual(result['jobs_executed'],1);self.assertEqual(len(result['unexecuted_jobs']),11)
        self.assertEqual(self.hold.read_bytes(),self.before);self.assertTrue(result['parent_hold_restored_exactly'])

    def test_api_failure_stops_batch_and_redacts(self):
        self.freeze();secret=self.key.read_text()
        failure=subprocess.CompletedProcess([],1,stdout='',stderr='Error '+secret)
        with patch.object(RUN.subprocess,'run',return_value=failure) as child:self.invoke()
        self.assertEqual(child.call_count,1);self.assertEqual(self.hold.read_bytes(),self.before)
        log=(Path(self.packet['jobs'][0]['folder'])/'stderr.txt').read_text()
        self.assertNotIn(secret,log);self.assertIn('[REDACTED]',log)

    def test_existing_lease_stops_before_claim(self):
        self.freeze();(self.here/'lease.json').write_bytes(b'preserve')
        with self.assertRaises(FileExistsError):self.invoke()
        self.assertFalse((self.here/'batch-claim.json').exists())
        self.assertEqual((self.here/'lease.json').read_bytes(),b'preserve')

    def test_non_png_is_preserved_and_stops_batch(self):
        from PIL import Image
        self.freeze()
        raw=Path(self.packet['jobs'][0]['folder'])/'raw.png'
        def jpeg(*args,**kwargs):
            Image.new('RGB',(16,16),'blue').save(raw,format='JPEG')
            return subprocess.CompletedProcess([],0,stdout='',stderr='')
        with patch.object(RUN.subprocess,'run',side_effect=jpeg) as child:self.invoke()
        self.assertEqual(child.call_count,1)
        result=json.loads((raw.parent/'result.json').read_bytes())
        self.assertEqual(result['status'],'IMAGE_FORMAT_CHECK_FAILED')
        with Image.open(raw) as image:self.assertEqual(image.format,'JPEG')
        self.assertEqual(self.hold.read_bytes(),self.before)

    def test_changed_packet_stops_before_second_call(self):
        from PIL import Image
        self.freeze()
        def mutate(*args,**kwargs):
            Image.new('RGBA',(16,16),(0,0,255,255)).save(Path(self.packet['jobs'][0]['folder'])/'raw.png')
            with (self.here/'packet-v2.json').open('a') as stream:stream.write(' ')
            return subprocess.CompletedProcess([],0,stdout='',stderr='')
        with patch.object(RUN.subprocess,'run',side_effect=mutate) as child:self.invoke()
        self.assertEqual(child.call_count,1)
        self.assertFalse((Path(self.packet['jobs'][1]['folder'])/'claim.json').exists())
        self.assertEqual(self.hold.read_bytes(),self.before)


if __name__=='__main__':unittest.main()
