"""Standard unittest: grid custody, timing, preservation and invalid dimensions."""
from pathlib import Path
import importlib.util
import tempfile
import unittest
from PIL import Image

spec=importlib.util.spec_from_file_location('atlas_export',Path(__file__).resolve().parents[1]/'tools/export_pose_atlas.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class AtlasExport(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='pose-atlas-export-');self.base=Path(self.temp.name).resolve()
        self.raw=self.base/'raw.png';im=Image.new('RGBA',(30,30))
        for i in range(8):
            for x in range(2,8):
                for y in range(2,8):im.putpixel((i%3*10+x,i//3*10+y),(20*i,255-20*i,50,255))
        im.save(self.raw);self.before=self.raw.read_bytes()

    def tearDown(self):self.temp.cleanup()

    def test_fixed_cells_once_playback_and_source_preservation(self):
        out=self.base/'export';r=module.extract(self.raw,out)
        self.assertEqual(r['cell'],[10,10]);self.assertEqual(r['ninth_cell'],'EMPTY')
        self.assertEqual(r['animation']['total_ms'],745);self.assertTrue(r['animation']['decoded_pixels_equal_selected'])
        self.assertEqual((out/'frames/F08.png').read_bytes(),(out/'frames/F01.png').read_bytes())
        self.assertNotEqual((out/'raw-cells/F08.png').read_bytes(),(out/'frames/F08.png').read_bytes())
        self.assertEqual(self.before,self.raw.read_bytes())

    def test_ninth_cell_residue_is_flagged_not_erased(self):
        im=Image.open(self.raw);im.putpixel((25,25),(255,0,0,255));im.save(self.raw)
        r=module.extract(self.raw,self.base/'export');self.assertEqual(r['ninth_cell'],'NONEMPTY_REQUIRES_REVIEW')
        self.assertEqual(r['rows'][8]['alpha_ge128'],1)

    def test_non_square_and_indivisible_rejected(self):
        for size in [(30,27),(31,31)]:
            with self.subTest(size=size):
                Image.new('RGBA',size).save(self.raw)
                with self.assertRaises(ValueError):module.extract(self.raw,self.base/'bad')
                self.assertFalse((self.base/'bad').exists())

    def test_existing_output_is_protected(self):
        out=self.base/'existing';out.mkdir();(out/'owner.txt').write_text('retain')
        with self.assertRaises(ValueError):module.extract(self.raw,out)
        self.assertEqual((out/'owner.txt').read_text(),'retain')

    def test_multi_direction_projection_uses_own_artifact_and_relative_paths(self):
        original_app=module.APP
        try:
            module.APP=self.base/'sprite-pose-lab';(module.APP/'viewer').mkdir(parents=True)
            (module.APP/'viewer/catalog.json').write_text('{"sequences":[]}',encoding='utf-8')
            round_path=module.APP/'evidence/experiments/R900'
            import json
            # E created first, NE second: selecting first glob must fail this case.
            for direction in ['E','NE']:
                raw=round_path/'attempts'/f'POSE-R900-{direction}-ATLAS-A01/raw.png';raw.parent.mkdir(parents=True)
                im=Image.open(self.raw).copy();im.putpixel((3,3),(240,30,90,255)if direction=='E'else(10,220,180,255));im.save(raw)
                (raw.parent/'inputs.json').write_text(json.dumps({'output_path':str(raw)}),encoding='utf-8')
                (raw.parent/'gui-result.json').write_text(json.dumps({'job_id':raw.parent.name,'raw_sha256':module.sha(raw),'raw_destination':str(raw)}),encoding='utf-8')
                guide=round_path/'guides'/f'{direction}-action-atlas.png';guide.parent.mkdir(parents=True,exist_ok=True);Image.new('RGB',(30,30),'white').save(guide)
            for direction in ['NE','E']:
                module.export_direction(round_path,direction,'TEST')
                with Image.open(round_path/'exports'/direction/'raw-cells/F01.png')as cell:
                    self.assertEqual(cell.getpixel((3,3)),(240,30,90,255)if direction=='E'else(10,220,180,255))
            data=json.loads((module.APP/'viewer/catalog.json').read_text(encoding='utf-8'))['sequences'][0]['directions']
            self.assertIn('POSE-R900-NE-ATLAS-A01',data['NE']['raw_atlas'])
            self.assertIn('POSE-R900-E-ATLAS-A01',data['E']['raw_atlas'])
            self.assertNotEqual(data['NE']['raw_atlas'],data['E']['raw_atlas'])
            self.assertTrue(data['NE']['frames'][7]['native_raw'].endswith('raw-cells/F08.png'))
            # A wrong expected raw hash must stop before source selection.
            meta=round_path/'attempts/POSE-R900-NE-ATLAS-A01/gui-result.json';m=json.loads(meta.read_text());m['raw_sha256']='0'*64;meta.write_text(json.dumps(m))
            with self.assertRaises(ValueError):module.raw_for_direction(round_path,'NE')
        finally:module.APP=original_app

    def test_same_direction_two_jobs_keep_their_raw_and_guide_pair(self):
        import json
        original_app=module.APP
        try:
            module.APP=self.base/'sprite-pose-lab';(module.APP/'viewer').mkdir(parents=True)
            (module.APP/'viewer/catalog.json').write_text('{"sequences":[]}',encoding='utf-8')
            base=module.APP/'evidence/experiments/R901'
            for arm,color in [('A',(240,30,90,255)),('B',(10,220,180,255))]:
                job=f'POSE-R901-W-ATLAS-{arm}-A01';raw=base/'attempts'/job/'raw.png';raw.parent.mkdir(parents=True)
                im=Image.open(self.raw).copy();im.putpixel((3,3),color);im.save(raw)
                (raw.parent/'inputs.json').write_text(json.dumps({'output_path':str(raw)}),encoding='utf-8')
                (raw.parent/'gui-result.json').write_text(json.dumps({'job_id':job,'raw_sha256':module.sha(raw),'raw_destination':str(raw)}),encoding='utf-8')
                guide=base/'guides'/f'{arm}.png';guide.parent.mkdir(exist_ok=True)
                Image.new('RGB',(30,30),'white'if arm=='A'else'gray').save(guide)
                module.export_direction(base,'W','TEST-'+arm,job_id=job,guide_path=guide,output_subdir=arm+'/W')
                with Image.open(base/'exports'/arm/'W/raw-cells/F01.png')as cell:self.assertEqual(cell.getpixel((3,3)),color)
            seq=json.loads((module.APP/'viewer/catalog.json').read_text(encoding='utf-8'))['sequences']
            self.assertIn('ATLAS-A-A01',seq[0]['directions']['W']['raw_atlas'])
            self.assertIn('/guides/A.png',seq[0]['directions']['W']['guide_atlas'])
            self.assertIn('ATLAS-B-A01',seq[1]['directions']['W']['raw_atlas'])
            self.assertIn('/guides/B.png',seq[1]['directions']['W']['guide_atlas'])
            with self.assertRaises(ValueError):module.raw_for_direction(base,'W','../outside')
            with self.assertRaises(ValueError):module.raw_for_direction(base,'W','POSE-R901-E-ATLAS-A-A01')
            with self.assertRaises(ValueError):module.export_direction(base,'W',job_id='POSE-R901-W-ATLAS-A-A01',guide_path=base/'guides/A.png',output_subdir='../../outside')
        finally:module.APP=original_app


if __name__=='__main__':unittest.main()
