import hashlib,sys,tempfile,unittest
from pathlib import Path
from PIL import Image
project=Path(__file__).resolve().parents[3];sys.path.insert(0,str(project/'tools'))
from export_locked_frame import compose_locked

class ExportBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.base=Path(self.temp.name)
        Image.new('RGBA',(2,2),(200,20,40,255)).save(self.base/'art.png')
        self.digest=hashlib.sha256((self.base/'art.png').read_bytes()).hexdigest()
        self.layer={'id':'ART','role':'FORMAL_AI_ART','source':'art.png','sha256':self.digest,'paste_xy':[3,4]}
    def tearDown(self):self.temp.cleanup()
    def test_guide_and_missing_role_are_refused(self):
        for role in ['GUIDE3D_RGBA',None]:
            with self.subTest(role=role),self.assertRaises(ValueError):compose_locked({'canvas':[10,10],'layers':[{**self.layer,'role':role}]},self.base)
    def test_guide_hash_cannot_be_relabelled_as_art(self):
        with self.assertRaises(ValueError):compose_locked({'canvas':[10,10],'layers':[self.layer],'forbidden_guide_raster_sha256':[self.digest]},self.base)
    def test_coordinates_place_art_on_a_new_transparent_cell(self):
        im,log=compose_locked({'canvas':[10,10],'layers':[self.layer]},self.base)
        self.assertEqual(im.getpixel((3,4)),(200,20,40,255));self.assertEqual(im.getpixel((0,0)),(0,0,0,0));self.assertEqual(log['guide_raster_reads'],0)
if __name__=='__main__':unittest.main()
