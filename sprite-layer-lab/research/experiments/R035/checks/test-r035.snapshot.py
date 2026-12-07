import importlib.util
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments"
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value); return value
prior = module("r035_prior", BASE / "R034/partition_layers.py")
core = module("r035_alpha", BASE / "R035/alpha_control.py")


class FractionalAlphaControlTests(unittest.TestCase):
    def test_independent_half_alpha_oracle_has_known_opaque_result(self):
        back = Image.new("RGBA", (2, 2), (255, 0, 255, 255))
        front = Image.new("RGBA", (2, 2), (200, 140, 90, 128))
        self.assertEqual(tuple(core.source_over_formula([back, front])[0, 0]), (227, 70, 172, 255))

    def test_non255_realistic_alpha_produces_sensitive_control_without_source_edit(self):
        image = Image.new("RGBA", (8, 8), (200, 140, 90, 253)); before = np.array(image)
        report, _ = core.make_control(prior.split_rgba, prior.visible_changed_pixels, image, Image.new("L", image.size, 255), Image.new("L", image.size, 255))
        self.assertEqual(report["positive_control_verdict"], "PASS_COMPOSITOR_ONLY")
        self.assertFalse(report["correct_RGBA_equal"])
        self.assertLessEqual(report["positive_independent_formula_max_LSB_error"], 1)
        np.testing.assert_array_equal(np.array(image), before)

    def test_opaque_regression_still_restores_original_exactly(self):
        image = Image.new("RGBA", (4, 4), (200, 140, 90, 255))
        report, _ = core.make_control(prior.split_rgba, prior.visible_changed_pixels, image, Image.new("L", image.size, 255), Image.new("L", image.size, 255))
        self.assertEqual(report["positive_control_verdict"], "PASS_COMPOSITOR_ONLY")
        self.assertTrue(report["correct_RGBA_equal"])

    def test_no_overlap_remains_insensitive_despite_correct_formula(self):
        image = Image.new("RGBA", (4, 4), (200, 140, 90, 253))
        report, _ = core.make_control(prior.split_rgba, prior.visible_changed_pixels, image, Image.new("L", image.size, 255), Image.new("L", image.size, 0))
        self.assertEqual(report["actual_overlap_pixels"], 0)
        self.assertEqual(report["positive_control_verdict"], "FAIL_OR_INSENSITIVE")


if __name__ == "__main__":
    unittest.main()
