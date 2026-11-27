import importlib.util
from pathlib import Path
import unittest

import numpy as np
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R034"
spec = importlib.util.spec_from_file_location("r034_partition", BASE / "partition_layers.py")
core = importlib.util.module_from_spec(spec); spec.loader.exec_module(core)


class VisibleOcclusionControlTests(unittest.TestCase):
    def test_binary_partition_preserves_semitransparent_edge_and_hidden_rgb(self):
        array = np.array([[[40, 80, 120, 128], [30, 40, 50, 0]], [[180, 100, 20, 255], [20, 10, 30, 77]]], dtype="uint8")
        mask = Image.fromarray(np.array([[255, 0], [0, 255]], dtype="uint8"))
        back, front = core.split_rgba(Image.fromarray(array), mask)
        np.testing.assert_array_equal(np.asarray(Image.alpha_composite(back, front)), array)

    def test_nonbinary_or_wrong_canvas_mask_is_refused(self):
        for mask in [Image.new("L", (3, 3), 127), Image.new("L", (2, 3), 255)]:
            with self.assertRaises(ValueError):
                core.split_rgba(Image.new("RGBA", (3, 3)), mask)

    def test_real_overlap_control_is_sensitive_and_mutant_is_local(self):
        reference = Image.new("RGBA", (16, 16), (200, 140, 90, 255))
        coremask = Image.new("L", (16, 16), 0); ImageDraw.Draw(coremask).rectangle((3, 4, 12, 11), fill=255)
        strip = Image.new("L", (16, 16), 0); ImageDraw.Draw(strip).rectangle((7, 0, 9, 15), fill=255)
        report, images = core.control_outputs(reference, coremask, strip)
        self.assertEqual(report["actual_overlap_pixels"], 24)
        self.assertEqual(report["actual_mutant_difference_pixels"], 24)
        self.assertEqual(report["positive_control_verdict"], "PASS_COMPOSITOR_ONLY")
        self.assertTrue(report["correct_RGBA_equal"])
        self.assertEqual(images["wrong-order"].getpixel((8, 2)), reference.getpixel((8, 2)))

    def test_no_overlap_cannot_validate_occlusion_even_if_reassembly_exact(self):
        reference = Image.new("RGBA", (16, 16), (200, 140, 90, 255))
        report, _ = core.control_outputs(reference, Image.new("L", (16, 16), 255), Image.new("L", (16, 16), 0))
        self.assertTrue(report["correct_RGBA_equal"])
        self.assertTrue(report["empty_order_equal"])
        self.assertEqual(report["empty_overlap_verdict"], "INSENSITIVE_NO_OVERLAP")
        self.assertEqual(report["positive_control_verdict"], "FAIL_OR_INSENSITIVE")

    def test_translucent_pixels_are_not_used_for_opaque_known_support(self):
        report, _ = core.control_outputs(Image.new("RGBA", (4, 4), (200, 140, 90, 128)), Image.new("L", (4, 4), 255), Image.new("L", (4, 4), 255))
        self.assertEqual(report["actual_overlap_pixels"], 0)
        self.assertNotEqual(report["positive_control_verdict"], "PASS_COMPOSITOR_ONLY")

    def test_zero_alpha_latent_rgb_is_not_a_visible_empty_order_difference(self):
        image = Image.new("RGBA", (8, 8), (91, 72, 53, 0))
        ImageDraw.Draw(image).rectangle((2, 2, 5, 5), fill=(200, 140, 90, 255))
        report, _ = core.control_outputs(image, Image.new("L", (8, 8), 255), Image.new("L", (8, 8), 0))
        self.assertTrue(report["empty_order_equal"])
        self.assertFalse(report["empty_raw_RGBA_equal"])
        self.assertEqual(report["positive_control_verdict"], "FAIL_OR_INSENSITIVE")

    def test_fixed_mapping_preserves_declared_origin_and_refuses_clipping(self):
        mapped = core.mapped(Image.new("RGBA", (8, 8), (100, 80, 60, 255)), {"side": 4, "origin": [20, 30]})
        self.assertEqual(mapped.getbbox(), (20, 30, 24, 34))
        with self.assertRaises(ValueError):
            core.mapped(Image.new("RGBA", (8, 8)), {"side": 4, "origin": [1022, 30]})


if __name__ == "__main__":
    unittest.main()
