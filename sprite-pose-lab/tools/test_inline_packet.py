"""Run authored JS with isolated mocked tools; no model/network calls."""
from pathlib import Path
import json
import subprocess
import tempfile
import unittest
import sys
import tui_motion_dispatch as t

class InlinePacketTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.job=Path(self.temp.name)/'POSE-UNIT-MOVE-E-A01';self.job.mkdir()
        self.packet={'prompt':'Exact Unicode姿勢; no rewriting','transparent_background':True,'referenced_image_paths':['a','b','c']};(self.job/'tool-packet.json').write_text(json.dumps(self.packet,ensure_ascii=False),encoding='utf-8')
    def run_code(self,hash_value=None,exit_code=0,prepared_code=None):
        code=prepared_code or t.inline_packet_code(self.job)
        loaded=subprocess.run([sys.executable,'-X','utf8','-c',t.PACKET_LOADER,str(self.job/'tool-packet.json')],capture_output=True,text=True,encoding='utf-8',check=True)
        values=json.loads(loaded.stdout)
        if hash_value:values[0]=hash_value
        payload=json.dumps(values,ensure_ascii=False)
        js='let calls=0,out=[];const tools={exec_command:async()=>('+json.dumps({'exit_code':exit_code,'output':payload})+'),image_gen__imagegen:async(packet)=>{calls++;return{output_hint:"unit-only",packet}}};const text=v=>out.push(v);const generatedImage=()=>{};const exit=()=>{throw new Error("UNIT_EXIT")};(async()=>{try{'+code+'}catch(e){if(e.message!=="UNIT_EXIT")throw e;}process.stdout.write(JSON.stringify({calls,out}));})();'
        p=subprocess.run(['node','--input-type=commonjs'],input=js,capture_output=True,text=True,encoding='utf-8',check=True)
        return code,json.loads(p.stdout)
    def test_exact_hashed_packet_reaches_only_one_mock_image_call(self):
        code,r=self.run_code();self.assertEqual(r['calls'],1);self.assertEqual(r['out'][0]['actual_tool_packet'],self.packet)
        self.assertLess(len(('Run JS verbatim ONCE in functions.exec; no extra tools/edits/retries:\n'+code).encode()),1000)
    def test_wrong_hash_stops_before_image_call(self):
        _,r=self.run_code('0'*64);self.assertEqual(r['calls'],0);self.assertEqual(r['out'][0]['stage'],'PREIMAGE_LOAD_FAILED')
    def test_failed_packet_read_stops_before_image_call(self):
        _,r=self.run_code(exit_code=1);self.assertEqual(r['calls'],0)
    def test_recovery_cannot_silently_use_inline_protocol(self):
        with self.assertRaisesRegex(ValueError,'original wrapper'):t.begin('R024',['POSE-R024-DASH-SW-A01'],'POSE-R024-DASH-SW-A01',True)

    def test_packet_change_after_expected_hash_uses_changed_bytes_and_blocks_image(self):
        code=t.inline_packet_code(self.job)
        changed={**self.packet,'prompt':'Different Unicode另一份可解析封包'}
        (self.job/'tool-packet.json').write_text(json.dumps(changed,ensure_ascii=False),encoding='utf-8')
        _,r=self.run_code(prepared_code=code);self.assertEqual(r['calls'],0)
        self.assertEqual(r['out'][0]['stage'],'PREIMAGE_LOAD_FAILED')

if __name__=='__main__':unittest.main()
