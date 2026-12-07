import importlib.util
from pathlib import Path
import unittest
import numpy as np
spec=importlib.util.spec_from_file_location('r043guide',Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R043/guide_core.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class GuideAlignmentControls(unittest.TestCase):
    def test_known_rotation_scale_translation_maps_both_anchors(self):
        A,t=m.similarity([1,2],[1,5],[10,20],[16,20]);np.testing.assert_allclose(m.apply([[1,2],[1,5],[2,2]],A,t),[[10,20],[16,20],[10,18]],atol=1e-12)
    def test_similarity_preserves_orientation_without_shear(self):
        A,t=m.similarity([0,0],[3,4],[7,9],[9,13]);self.assertGreater(np.linalg.det(A),0);s=np.linalg.svd(A,compute_uv=False);self.assertAlmostEqual(s[0],s[1]);self.assertAlmostEqual(s[0],np.sqrt(20)/5)
    def test_degenerate_or_unknown_landmarks_refused(self):
        for anchors in [([0,0],[0,0],[1,1],[2,2]),([0,0],[1,1],[2,2],[2,2]),([0,np.nan],[1,1],[2,2],[3,3])]:
            with self.assertRaises(ValueError):m.similarity(*anchors)
if __name__=='__main__':unittest.main()
