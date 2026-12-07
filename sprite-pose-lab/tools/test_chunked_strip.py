from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import redirect_stdout
import io,json,shutil,tempfile,unittest
from PIL import Image,ImageDraw
import process_chunked_strip as c

class ChunkedStripTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.job=self.base/'attempts/UNIT';self.job.mkdir(parents=True)
        (self.base/'inputs').mkdir();shutil.copyfile(Path(c.__file__).with_name('process_padded_strip.py'),self.base/'inputs/padded-core.py')
        self.inputs={'layout':'CHUNKED_EQUAL_COLUMNS','part':'PART1','source_frame_indices':[0,1,2,3],'grid':[4,1],'direction':'E','padding':{'top':70}}
        self.write(self.job/'inputs.json',self.inputs);self.write(self.base/'contract.json',{'return_gate':{'aspect':1672/558,'absolute_tolerance':0.02,'minimum_column_width':256}})
        checker=self.base/'checker.py';checker.write_text('unit fixture only')
        self.addCleanup(patch.stopall);patch.object(c,'CHECKER',checker).start()
        patch.object(c.subprocess,'run',return_value=SimpleNamespace(stdout='fixture',stderr='',returncode=0)).start()
        self.image=Image.new('RGBA',(1672,558));d=ImageDraw.Draw(self.image)
        for i in range(4):d.rectangle((i*418+100,180,i*418+180,400),fill=(30+i,60,90,255))
        self.save()
    def write(self,p,obj):p.write_text(json.dumps(obj),encoding='utf-8')
    def save(self):self.image.save(self.job/'raw.png');self.write(self.job/'gui-result.json',{'raw_sha256':c.p.sha(self.job/'raw.png')})
    def run_extract(self):
        with redirect_stdout(io.StringIO()):return c.extract(self.base,'UNIT')
    def test_valid_part_retains_source_pixels_and_does_not_publish_full_cycle(self):
        r=self.run_extract();self.assertEqual(r['status'],'PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING');self.assertFalse(r['full_cycle_exported'])
        joined=Image.new('RGBA',self.image.size)
        for i in range(4):
            with Image.open(self.base/f'parts/E/PART1/native-cells/F{i+1:02}.png')as im:joined.paste(im,(i*418,0))
        self.assertEqual(joined.tobytes(),self.image.tobytes());self.assertEqual(r['checker_invocations'],16)
    def test_crossing_boundary_retained_as_failure(self):
        ImageDraw.Draw(self.image).rectangle((417,250,418,260),fill=(0,0,0,255));self.save()
        r=self.run_extract();self.assertEqual(r['status'],'FAIL_SOLID_COLUMN_EDGE');self.assertTrue((self.base/'parts/E/PART1/receipt.json').is_file())
    def test_solid_below_mapping_is_not_silently_clipped_into_success(self):
        self.image.putpixel((100,557),(0,0,0,255));self.save();r=self.run_extract()
        self.assertEqual(r['status'],'FAIL_SOLID_MAPPING_LOSS');self.assertGreater(sum(v['outside_alpha_ge128']for v in r['records']),0)
    def test_duplicate_phase_id_rejected_before_export(self):
        self.inputs['source_frame_indices']=[0,1,1,3];self.write(self.job/'inputs.json',self.inputs)
        with self.assertRaisesRegex(ValueError,'phases'):self.run_extract()
    def test_pair_equal_matrix_but_different_native_height_rejected(self):
        a={'status':'PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING','dimensions':[1672,558],'shared_matrix':{'scale':1,'translation':[0,-70]},'global_source_indices':[0,1,2,3]}
        b={**a,'dimensions':[1672,559],'global_source_indices':[4,5,6,7]}
        with self.assertRaisesRegex(ValueError,'dimensions'):c.validate_pair(a,b)
    def test_second_part_cannot_repeat_first_four_phases(self):
        a={'status':'PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING','dimensions':[1672,558],'shared_matrix':{'scale':1,'translation':[0,-70]},'global_source_indices':[0,1,2,3]}
        with self.assertRaisesRegex(ValueError,'phase'):c.validate_pair(a,a)

if __name__=='__main__':unittest.main()
