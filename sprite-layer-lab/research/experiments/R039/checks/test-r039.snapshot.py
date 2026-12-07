from pathlib import Path
import importlib.util
import unittest
import numpy as np
from PIL import Image

path=Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R039/material_core.py'
spec=importlib.util.spec_from_file_location('r039_material',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class MaterialProtectionTests(unittest.TestCase):
    def setUp(self):
        self.original=np.array([[[44,55,66,0],[10,20,30,240]],[[70,80,90,252],[99,88,77,128]]],dtype=np.uint8)
        self.source=Image.fromarray(self.original);self.mask=Image.fromarray(np.array([[0,255],[255,0]],dtype=np.uint8))
        self.raw=Image.fromarray(np.full((2,2,4),255,dtype=np.uint8))

    def test_rgb_only_preserves_all_alpha_and_exterior_including_hidden_rgb(self):
        out,patch,report=module.replace_material(self.source,self.source,self.raw,self.mask,[])
        a=np.array(out);np.testing.assert_array_equal(a[:,:,3],self.original[:,:,3]);np.testing.assert_array_equal(a[[0,1],[0,1]],self.original[[0,1],[0,1]])
        np.testing.assert_array_equal(a[0,1,:3],[255,255,255]);self.assertEqual(np.array(patch)[0,1,3],240)
        self.assertEqual(report['outside_mask_RGBA_changed_pixels'],0)

    def test_rejects_low_candidate_support_instead_of_painting_hidden_rgb(self):
        a=np.array(self.raw);a[0,1,3]=179
        with self.assertRaisesRegex(ValueError,'Candidate interior'):module.replace_material(self.source,self.source,Image.fromarray(a),self.mask,[])

    def test_rejects_source_region_that_is_not_visible_base(self):
        a=self.original.copy();a[0,1,3]=179;im=Image.fromarray(a)
        with self.assertRaisesRegex(ValueError,'Source interior'):module.replace_material(im,im,self.raw,self.mask,[])

    def test_rejects_contributing_layer_and_base_final_difference(self):
        overlay=np.zeros_like(self.original);overlay[0,1,3]=1
        with self.assertRaisesRegex(ValueError,'Another layer'):module.replace_material(self.source,self.source,self.raw,self.mask,[Image.fromarray(overlay)])
        a=self.original.copy();a[0,1,0]+=1
        with self.assertRaisesRegex(ValueError,'does not equal final'):module.replace_material(Image.fromarray(a),self.source,self.raw,self.mask,[])

    def test_no_nonsquare_fit_or_soft_mask(self):
        with self.assertRaisesRegex(ValueError,'Nonsquare'):module.fixed_canvas(Image.new('RGBA',(3,2)))
        mask=np.array(self.mask);mask[0,0]=128
        with self.assertRaisesRegex(ValueError,'binary'):module.replace_material(self.source,self.source,self.raw,Image.fromarray(mask),[])

    def test_global_minimum_one_does_not_mean_opaque_or_reject_valid_interior(self):
        raw=np.array(self.raw);raw[0,0,3]=1
        out,_,_=module.replace_material(self.source,self.source,Image.fromarray(raw),self.mask,[])
        np.testing.assert_array_equal(np.array(out)[:,:,3],self.original[:,:,3])

    def test_candidate_recipe_does_not_inherit_parent_export_receipts(self):
        parent={'action':'atk01','direction':'SE','frame':'F02','canvas':[2,2],'pivot':[1,1],'layers':[{'id':'base'}],
            'final_sha256':'OLDHASH','raster_reads_in_local_export':[{'source':'OLD'}],'local_patch':'OLDREPAIR'}
        out=module.candidate_recipe(parent,'old-recipe.json','RECIPEHASH')
        self.assertNotIn('final_sha256',out);self.assertNotIn('raster_reads_in_local_export',out);self.assertNotIn('local_patch',out)
        self.assertIn('HISTORICAL_INPUT',out['historical_parent_recipe']['scope']);out['layers'][0]['id']='changed'
        self.assertEqual(parent['layers'][0]['id'],'base')


if __name__=='__main__':unittest.main()
