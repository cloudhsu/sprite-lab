import importlib.util
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R036"
spec=importlib.util.spec_from_file_location("r036_core",BASE/"contact_core.py")
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)


class ContactWindowTests(unittest.TestCase):
    def test_replacement_keeps_inside_rgba_and_outside_bytes_without_second_alpha(self):
        baseline=Image.new("RGBA",(12,12),(30,50,70,255))
        raw=Image.new("RGBA",(4,4),(190,120,80,128));raw.putpixel((0,0),(91,72,53,0))
        window,result=core.replace_window(baseline,raw,{"origin":[3,4],"side":4})
        np.testing.assert_array_equal(np.asarray(result)[4:8,3:7],np.asarray(raw))
        self.assertEqual(result.getpixel((3,4)),(91,72,53,0))
        self.assertEqual(result.getpixel((4,5)),(190,120,80,128))
        self.assertEqual(result.getpixel((2,4)),baseline.getpixel((2,4)))

    def test_nonsquare_or_outside_window_is_refused_without_fitting(self):
        for raw,mapping in [(Image.new("RGBA",(3,4)),{"origin":[1,1],"side":4}),(Image.new("RGBA",(4,4)),{"origin":[9,9],"side":4})]:
            with self.assertRaises(ValueError):core.replace_window(Image.new("RGBA",(12,12)),raw,mapping)

    def test_actual1254_canvas_uses_pixel_center_inverse(self):
        p={"xy":[626.5,626.5],"uncertainty_radius_px":12.54}
        mapped=core.map_point(p,[1254,1254],{"origin":[432,304],"side":96})
        self.assertEqual(mapped["xy"],[479.5,351.5])
        self.assertAlmostEqual(mapped["radius"],.96)

    def test_both_annotation_radii_can_change_apparent_alignment_to_unknown(self):
        source={"xy":[20,20],"uncertainty_radius_px":1,"feature_kind":"VISIBLE_TIP"}
        candidate={"xy":[22,20],"uncertainty_radius_px":1,"feature_kind":"VISIBLE_TIP"}
        result=core.compare_feature(source,candidate,[96,96],[96,96],{"origin":[0,0],"side":96},3)
        self.assertEqual(result["error_interval"],[0,4])
        self.assertEqual(result["verdict"],"UNKNOWN_THRESHOLD_OVERLAP")

    def test_null_or_different_feature_does_not_become_alignment_pass(self):
        source={"xy":[20,20],"uncertainty_radius_px":1,"feature_kind":"VISIBLE_TIP"}
        for candidate in [{"xy":None,"feature_kind":"VISIBLE_TIP"},{"xy":[20,20],"uncertainty_radius_px":1,"feature_kind":"RIG_JOINT_CENTER"}]:
            result=core.compare_feature(source,candidate,[96,96],[96,96],{"origin":[0,0],"side":96})
            self.assertTrue(result["verdict"].startswith("UNKNOWN"))


if __name__=="__main__":unittest.main()
