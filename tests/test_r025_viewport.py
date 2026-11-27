"""Predeclared viewport must preserve comparable projected geometry and failure."""
from pathlib import Path
import importlib.util
import json
import math
import sys
import unittest

BASE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R025"
spec=importlib.util.spec_from_file_location("r025_viewport",BASE/"viewport.py")
module=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=module
spec.loader.exec_module(module)
Viewport=module.Viewport


class FixedViewportTests(unittest.TestCase):
    def test_new_control_and_viewport_return_same_canonical_guide_points(self):
        contract=json.loads((BASE/"contracts/trial-v2.json").read_text(encoding="utf-8"))
        for group in "AV":
            space=contract["viewport"][group]
            transform=Viewport(tuple(space["origin"]),space["side"])
            for side in (1024,1254):
                for point in contract["geometry"]["target_points"].values():
                    result=transform.native_to_canonical(transform.canonical_to_native(point,side),side)
                    self.assertAlmostEqual(result[0],point[0],places=10)
                    self.assertAlmostEqual(result[1],point[1],places=10)

    def test_known_length_failure_remains_failure_without_bbox_fit(self):
        expected=39.900486212576396
        a=[480,350];b=[500,390]
        # Artificial source has a doubled weapon segment in canonical units.
        bad=[a[i]+2*(b[i]-a[i]) for i in range(2)]
        for space in [Viewport((0,0),1024),Viewport((144,128),704)]:
            first=space.native_to_canonical(space.canonical_to_native(a,1254),1254)
            second=space.native_to_canonical(space.canonical_to_native(bad,1254),1254)
            self.assertGreater(math.dist(first,second),expected*1.15)
            self.assertAlmostEqual(math.dist(first,second),math.dist(a,bad))

    def test_radial_uncertainty_uses_same_fixed_pixel_unit(self):
        space=Viewport((144,128),704)
        self.assertAlmostEqual(space.radius_to_canonical(8,1254),8*704/1254)
        self.assertLess(space.radius_to_canonical(8,1254),Viewport((0,0),1024).radius_to_canonical(8,1254))
        with self.assertRaises(ValueError):space.radius_to_canonical(-1,1254)

    def test_pixel_center_edges_match_declared_crop_boundaries(self):
        space=Viewport((144,128),704)
        self.assertEqual(space.native_to_canonical([-0.5,-0.5],1024),[143.5,127.5])
        self.assertEqual(space.native_to_canonical([1023.5,1023.5],1024),[847.5,831.5])
        with self.assertRaises(ValueError):space.native_to_canonical([0,0],0)
