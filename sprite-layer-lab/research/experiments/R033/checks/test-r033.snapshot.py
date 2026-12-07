import importlib.util
from pathlib import Path
import unittest

BASE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R033"
spec = importlib.util.spec_from_file_location("r033_screen", BASE / "contact_screen.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)


def envelope(box, radius=0, supported=True):
    return {"feature_kind": "VISIBLE_COMPONENT_ENVELOPE", "box_native_xyxy": box,
            "boundary_uncertainty_native_px": radius, "complete_visible_envelope_supported": supported}


class FixedContactExclusionTests(unittest.TestCase):
    identity = {"origin": [0, 0], "side": 1254}

    def test_distant_expanded_envelopes_reject_only_this_fixed_registration(self):
        result = core.screen(envelope([10, 10, 20, 20]), envelope([30, 30, 40, 40]), self.identity, self.identity)
        self.assertEqual(result["per_axis_separation_canonical_px"], [9, 9])
        self.assertEqual(result["verdict"], "REJECT_FIXED_REGISTRATION_CONTACT")
        self.assertFalse(result["contact_pass"])
        self.assertFalse(result["adoption_allowed"])

    def test_uncertainty_can_prevent_an_otherwise_false_rejection(self):
        result = core.screen(envelope([10, 10, 20, 20], 5), envelope([25, 10, 30, 20], 5), self.identity, self.identity)
        self.assertEqual(result["gap_lower_bound_canonical_px"], 0)
        self.assertEqual(result["verdict"], "UNKNOWN_NOT_EXCLUDED")

    def test_touching_expanded_bounds_are_unknown_not_contact_pass(self):
        result = core.screen(envelope([10, 10, 20, 20]), envelope([21, 10, 30, 20]), self.identity, self.identity)
        self.assertEqual(result["verdict"], "UNKNOWN_NOT_EXCLUDED")
        self.assertFalse(result["contact_pass"])

    def test_float_tail_gap_does_not_reject(self):
        result = core.screen(envelope([10, 10, 20, 20]), envelope([21+1e-10, 10, 30, 20]), self.identity, self.identity)
        self.assertLess(result["gap_lower_bound_canonical_px"], 1e-8)
        self.assertEqual(result["verdict"], "UNKNOWN_NOT_EXCLUDED")

    def test_unobservable_or_unsupported_envelope_cannot_reject(self):
        for hand in [envelope(None), envelope([10, 10, 20, 20], supported=False)]:
            result = core.screen(hand, envelope([50, 50, 60, 60]), self.identity, self.identity)
            self.assertEqual(result["verdict"], "UNKNOWN_UNOBSERVABLE")
            self.assertIsNone(result["gap_lower_bound_canonical_px"])

    def test_native_window_extents_include_raster_coverage_after_inverse(self):
        result = core.expanded_box(envelope([0, 0, 1253, 1253]), {"origin": [384, 320], "side": 192})
        for got, expected in zip(result["expanded_xyxy"], [383.5, 319.5, 575.5, 511.5]):
            self.assertAlmostEqual(got, expected)

    def test_palm_points_and_invalid_bounds_are_not_accepted_as_envelopes(self):
        invalid = envelope([10, 10, 20, 20])
        invalid["feature_kind"] = "AI_IMAGE_PROXY"
        with self.assertRaises(AssertionError):
            core.expanded_box(invalid, self.identity)
        for box, radius in [([20, 10, 10, 20], 0), ([10, 10, 20, 20], -1), ([10, 10, float("nan"), 20], 0)]:
            with self.assertRaises(ValueError):
                core.expanded_box(envelope(box, radius), self.identity)


if __name__ == "__main__":
    unittest.main()
