import importlib.util
import json
import math
from pathlib import Path
import unittest
import sys

from PIL import Image

BASE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R030"
spec = importlib.util.spec_from_file_location("r030_test_core", BASE / "measurement_core.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
sys.path.insert(0, str(BASE))
spec2 = importlib.util.spec_from_file_location("r030_test_wrapper", BASE / "measure_arms.py")
wrapper = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(wrapper)
sys.path.pop(0)


class ArmViewportTests(unittest.TestCase):
    def test_source_only_rejects_either_assembly_permission(self):
        for field in ("diagnostic_assembly_allowed", "production_composite_allowed"):
            with self.subTest(field=field):
                obs = {"diagnostic_assembly_allowed": False, "production_composite_allowed": False}
                obs[field] = True
                with self.assertRaisesRegex(ValueError, "explicit false"):
                    wrapper.validate_source_only_permission(obs)

    def test_source_only_requires_explicit_scope_fields(self):
        with self.assertRaises(ValueError):
            wrapper.validate_source_only_permission({})
        wrapper.validate_source_only_permission({"diagnostic_assembly_allowed": False, "production_composite_allowed": False})

    def test_b_guide_retains_all_arm_pixels_without_context_claim(self):
        with Image.open(BASE / "inputs/01-A-target1024.png") as whole, Image.open(BASE / "inputs/01-B-native192.png") as crop:
            self.assertEqual(whole.crop((384, 320, 576, 512)).tobytes(), crop.tobytes())
            self.assertEqual(sum(v > 0 for v in whole.getchannel("A").get_flattened_data()), sum(v > 0 for v in crop.getchannel("A").get_flattened_data()))
        selection = json.loads((BASE / "checks/guide-only-viewport-selection.json").read_text("utf-8"))
        self.assertFalse(selection["body_complete_in_B"])
        self.assertLess(selection["selected_body_alpha"], selection["whole_body_alpha"])

    def test_192_native_inverse_recovers_known_canonical_upperarm(self):
        contract = json.loads((BASE / "contracts/trial-v1.json").read_text("utf-8"))
        points = contract["geometry"]["target_points"]
        native = lambda p: [(v + .5 - o) * 1254 / 192 - .5 for v, o in zip(p, [384, 320])]
        obs = {"canvas": [1254, 1254], "observed_points": {"sleeve_root": {"xy": native(points["Rshoulder"]), "uncertainty_radius_px": 2}, "elbow": {"xy": native(points["Relbow"]), "uncertainty_radius_px": 2}}}
        row = core.analyze_job("ARM_HAND", obs, contract, contract["coordinate_mapping"]["B"])
        self.assertAlmostEqual(row["lengths"]["shoulder_to_elbow_proxy"]["value"], math.dist(points["Rshoulder"], points["Relbow"]))
        self.assertEqual(row["scale_verdict"], "PASS_PROXY_LENGTHS_ONLY")
        self.assertIsNone(row["points"]["wrist_mouth"]["xy"])
        self.assertEqual(row["points"]["grip_axis_proxy"]["status"], "NOT_APPLICABLE_SINGLE_SOURCE")
        self.assertEqual(row["handedness_status"], "UNKNOWN")

    def test_prompts_differ_only_in_landmark_sentence(self):
        a, b = [(BASE / "contracts" / (g + "-core.txt")).read_text("utf-8") for g in "AB"]
        strip = lambda text: text.split("On the1024square")[0] + text.split("these are context points", 1)[1]
        self.assertEqual(strip(a), strip(b))
        self.assertIn("do not render it or reconstruct its cropped-away areas", a)


if __name__ == "__main__":
    unittest.main()
