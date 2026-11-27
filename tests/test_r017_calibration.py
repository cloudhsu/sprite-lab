from pathlib import Path
import importlib.util
import unittest

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / 'sprite-layer-lab/evidence/experiments/R017/probe.py'
SPEC = importlib.util.spec_from_file_location('r017_probe', SOURCE)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CalibrationControls(unittest.TestCase):
    def test_corruption_is_limited_to_declared_mask_and_preserves_alpha(self):
        _, observed, truth, injection = MODULE.fixtures()[1]
        self.assertTrue(np.array_equal(observed[:, :, 3], truth[:, :, 3]))
        self.assertFalse(np.any(observed[~injection] != truth[~injection]))

    def test_rgb_candidate_preserves_alpha_and_does_not_claim_complete_repair(self):
        _, observed, truth, injection = MODULE.fixtures()[1]
        after, selected = MODULE.rgb_candidate(observed)
        self.assertTrue(np.array_equal(after[:, :, 3], observed[:, :, 3]))
        before_error = np.abs(observed[injection, :3].astype(float) - truth[injection, :3]).sum()
        after_error = np.abs(after[injection, :3].astype(float) - truth[injection, :3]).sum()
        self.assertLess(after_error, before_error)
        self.assertGreater(after_error, 0)  # Frozen radius leaves unresolved pixels.

    def test_no_sufficient_alpha_donor_keeps_translucent_metal_unchanged(self):
        _, observed, truth, _ = MODULE.fixtures()[3]
        after, selected = MODULE.rgb_candidate(observed)
        self.assertFalse(selected.any())
        self.assertTrue(np.array_equal(after, truth))

    def test_alpha_ablation_keeps_rgb_but_can_remove_valid_metal(self):
        _, observed, truth, _ = MODULE.fixtures()[3]
        after = MODULE.alpha_ablation(observed)
        self.assertTrue(np.array_equal(after[:, :, :3], observed[:, :, :3]))
        self.assertGreater(np.count_nonzero(truth[:, :, 3]), 0)
        self.assertEqual(np.count_nonzero(after[:, :, 3]), 0)

    def test_clean_pale_material_can_be_flagged_without_any_contamination(self):
        _, observed, truth, injection = MODULE.fixtures()[2]
        self.assertFalse(injection.any())
        flags, _ = MODULE.flag_mask(observed)
        self.assertGreater(np.count_nonzero(flags), 0)
        self.assertTrue(np.array_equal(observed, truth))


if __name__ == '__main__':
    unittest.main()
