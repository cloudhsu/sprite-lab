from pathlib import Path
from io import BytesIO
import asyncio,hashlib,importlib.util,tempfile,unittest
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('comfy_trial_v3',ROOT/'sprite-comfyui-lab/research/experiments/R003/run_trial_v3.py')
trial=importlib.util.module_from_spec(spec);spec.loader.exec_module(trial)

class ComfyTrialV3Tests(unittest.TestCase):
    def setUp(self):
        self.temp_root=(ROOT/'sprite-comfyui-lab/runtime/R003/unit-tests-v3').resolve()
        if not self.temp_root.is_relative_to(ROOT.resolve()):raise ValueError('Fixture escaped workspace')
        self.temp_root.mkdir(parents=True,exist_ok=True)
    def test_changed_bound_json_rejected(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as folder:
            p=Path(folder)/'api.json';p.write_bytes(b'{"seed":42}');digest=hashlib.sha256(p.read_bytes()).hexdigest();p.write_bytes(b'{"seed":43}')
            with self.assertRaises(ValueError):trial.load_bound_json(p,digest)
    def test_frozen_payload_does_not_follow_later_file_change(self):
        with tempfile.TemporaryDirectory(dir=self.temp_root) as folder:
            p=Path(folder)/'api.json';p.write_bytes(b'{"seed":42}');frozen=trial.load_bound_json(p,hashlib.sha256(p.read_bytes()).hexdigest());p.write_bytes(b'{"seed":43}')
            self.assertEqual(frozen,{'seed':42})
    def test_foreign_sampler_does_not_count(self):
        self.assertFalse(trial.is_own_sampler_event({'type':'executing','data':{'prompt_id':'other','node':'3'}},'mine'))
        self.assertTrue(trial.is_own_sampler_event({'type':'executing','data':{'prompt_id':'mine','node':'3'}},'mine'))
    def test_targeted_cleanup_checks_success_status(self):
        calls=[]
        class Response:
            status=200
            async def read(self):return b''
        class Session:
            async def post(self,url,json):calls.append((url,json));return Response()
        asyncio.run(trial.interrupt_owned(Session(),'owned-id'))
        self.assertEqual(calls,[(trial.SERVER+'/interrupt',{'prompt_id':'owned-id'}),(trial.SERVER+'/queue',{'delete':['owned-id']})])
    def test_cleanup_error_is_not_silently_successful(self):
        calls=[]
        class Response:
            status=503
            async def read(self):return b''
        class Session:
            async def post(self,url,json):calls.append(url);return Response()
        with self.assertRaisesRegex(RuntimeError,'503'):asyncio.run(trial.interrupt_owned(Session(),'owned-id'))
        self.assertEqual(len(calls),2)
    def test_jpeg_is_decoded_but_not_counted_as_png(self):
        stream=BytesIO();Image.new('RGB',(512,512)).save(stream,format='JPEG')
        result=trial.inspect_image(stream.getvalue())
        self.assertFalse(result['png_decoded']);self.assertFalse(result['valid_opaque_canvas'])
    def test_rgba_opacity_is_checked(self):
        for alpha,valid in ((0,False),(255,True)):
            with self.subTest(alpha=alpha):
                stream=BytesIO();Image.new('RGBA',(512,512),(1,2,3,alpha)).save(stream,format='PNG');result=trial.inspect_image(stream.getvalue())
                self.assertTrue(result['png_decoded']);self.assertEqual(result['valid_opaque_canvas'],valid)

if __name__=='__main__':unittest.main()
