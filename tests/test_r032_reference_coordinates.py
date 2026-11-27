import importlib.util
from pathlib import Path
import unittest

import numpy as np
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parents[1] / "sprite-layer-lab/evidence/experiments/R032"
spec = importlib.util.spec_from_file_location("r032_test_calibration", BASE / "calibrate.py")
calibration = importlib.util.module_from_spec(spec); spec.loader.exec_module(calibration)


class ReferenceCoordinateTests(unittest.TestCase):
    def test_raster_boundary_and_center_index_are_half_pixel_apart(self):
        renderer = calibration.module(BASE / "inputs/pose3d_renderer.py", "r032_test_renderer")
        camera = {"views": {"SE": 0}, "pitch_degrees": 0, "scale_px_per_unit": 10, "origin": [7, 20]}
        boundary = calibration.boundary512([[2, 3, 5]], camera, renderer)
        np.testing.assert_allclose(boundary, [[27, -30]], atol=1e-12)
        np.testing.assert_allclose(calibration.center_index1024(boundary), [[53.5, -60.5]], atol=1e-12)

    def test_orthographic_regular_ring_centroid_is_not_its_lower_extreme(self):
        renderer = calibration.module(BASE / "inputs/pose3d_renderer.py", "r032_ring_renderer")
        theta = np.arange(10)*2*np.pi/10
        center = np.array([1., 2., 3.]); ring = center + np.column_stack((np.cos(theta)*.3, np.sin(theta)*.3, np.zeros(10)))
        camera = {"views": {"SE": -45}, "pitch_degrees": 30, "scale_px_per_unit": 125, "origin": [256, 390]}
        projected = calibration.center_index1024(calibration.boundary512(ring, camera, renderer))
        expected = calibration.center_index1024(calibration.boundary512([center], camera, renderer))[0]
        np.testing.assert_allclose(projected.mean(axis=0), expected, atol=1e-10)
        self.assertGreater(projected[:, 1].max()-expected[1], 10)

    def test_marker_image_recovery_and_192_mapping_preserve_known_index(self):
        image = Image.new("RGBA", (1024, 1024), (63, 77, 112, 255))
        ImageDraw.Draw(image).ellipse((356, 780, 364, 788), fill=(255, 32, 32, 255))
        center, count = calibration.recover_color_center(image, (255, 32, 32))
        self.assertEqual(center, [360, 784]); self.assertGreater(count, 40)
        mapping = {"origin": [384, 320], "side": 192}
        self.assertEqual(calibration.to_canonical(center, mapping), [451.09375, 466.59375])
        np.testing.assert_allclose(calibration.to_request([451.09375, 466.59375], mapping), center, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
