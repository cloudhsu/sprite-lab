"""Standard unittest checks for the bounded front postprocessing experiment."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('front_postprocess_matrix', ROOT/'sprite-pixel-lab/tools/front_postprocess_matrix.py')
matrix = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(matrix)


class FrontPostprocessMatrixTests(unittest.TestCase):
    def test_three_historical_baselines_replay_exactly(self):
        gate = matrix.gate_baselines(matrix.source_records())
        self.assertEqual(gate['status'], 'PASS')
        self.assertEqual(len(gate['rows']), 3)
        self.assertTrue(all(r['geometry_equal'] and r['historical_pixels_equal'] and r['new_processor_pixels_equal'] for r in gate['rows']))

    def test_geometry_is_fixed_when_output_alpha_threshold_changes(self):
        raw=Image.new('RGBA',(8,8),(30,60,90,80))
        geometry={'source_alpha_bbox':[2,2,6,6],'resized_size':[2,2],'origin_xy':[7,11],'canvas_size':[128,128]}
        before=repr(geometry)
        low,*_=matrix.process(raw,geometry,dict(matrix.BASE_RECIPE,alpha_threshold=64))
        high,*_=matrix.process(raw,geometry,dict(matrix.BASE_RECIPE,alpha_threshold=192))
        self.assertEqual(low.getbbox(),(7,11,9,13))
        self.assertIsNone(high.getbbox())
        self.assertEqual(repr(geometry),before)

    def test_hidden_rgb_is_zero_in_final(self):
        small=Image.fromarray(np.array([[[255,25,190,0],[100,120,140,200]]],dtype=np.uint8))
        geometry={'canvas_size':[128,128],'origin_xy':[10,12]}
        final,_=matrix.finish_small(small,geometry,128)
        rgba=np.array(final)
        self.assertTrue(np.all(rgba[rgba[:,:,3]==0]==0))
        self.assertEqual(tuple(rgba[12,11,3:]),(255,))

    def test_premultiplication_does_not_bleed_hidden_red(self):
        raw=Image.fromarray(np.array([[[255,0,0,0],[0,0,255,255]]],dtype=np.uint8))
        for linear in [False,True]:
            result=np.array(matrix.float_premultiplied_box(raw,(1,1),linear))[0,0]
            self.assertEqual(tuple(result),(0,0,255,128))

    def test_linear_light_average_differs_from_encoded_srgb(self):
        raw=Image.fromarray(np.array([[[0,0,0,255],[255,255,255,255]]],dtype=np.uint8))
        srgb=np.array(matrix.float_premultiplied_box(raw,(1,1),False))[0,0]
        linear=np.array(matrix.float_premultiplied_box(raw,(1,1),True))[0,0]
        self.assertEqual(tuple(srgb),(128,128,128,255))
        self.assertEqual(tuple(linear),(188,188,188,255))

    def test_all_transparent_average_has_no_hidden_color(self):
        raw=Image.new('RGBA',(4,4),(240,80,120,0))
        self.assertEqual(matrix.float_premultiplied_box(raw,(1,1),True).getpixel((0,0)),(0,0,0,0))

    def test_each_round_changes_only_declared_factor(self):
        for definition in matrix.ROUNDS.values():
            for name,delta in definition['options']:
                self.assertTrue(set(delta).issubset({definition['factor']}),name)

    def test_diff_separates_alpha_add_remove_from_common_rgb(self):
        a=Image.new('RGBA',(128,128))
        b=a.copy();a.putpixel((3,4),(10,20,30,255));b.putpixel((5,6),(10,20,30,255))
        diff,*_=matrix.metrics(b,a)
        self.assertEqual(diff['rgba_changed_pixels'],2)
        self.assertEqual(diff['alpha_added_pixels'],1)
        self.assertEqual(diff['alpha_removed_pixels'],1)
        self.assertEqual(diff['rgb_changed_on_common_visible_pixels'],0)


if __name__=='__main__':
    unittest.main()
