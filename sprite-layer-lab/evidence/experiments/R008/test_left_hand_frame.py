import unittest
import numpy as np
from build_left_hand_guide import left_frame
class LeftHandFrameTests(unittest.TestCase):
    def test_neutral_forward_elbow_has_thumb_up_and_palm_inward(self):
        a,p,t=left_frame([0,0,-1],[1,0,0]);np.testing.assert_allclose(a,[0,-1,0]);np.testing.assert_allclose(p,[0,1,0]);np.testing.assert_allclose(t,[0,0,1])
    def test_straight_uses_anatomical_rest_axis_without_flip(self):
        for f in [-.001,0,.001]:
            a,p,t=left_frame([0,0,-1],[f,0,-1]);self.assertGreater(np.dot(p,[0,1,0]),.999);self.assertGreater(t[0],.999)
    def test_frame_is_orthonormal_and_has_fixed_left_chirality(self):
        a,p,t=left_frame([-.1,-.7,-.7],[.6,.1,-.8]);M=np.column_stack((t,np.array([.6,.1,-.8])/np.linalg.norm([.6,.1,-.8]),p))
        np.testing.assert_allclose(M.T@M,np.eye(3),atol=1e-12);self.assertAlmostEqual(np.linalg.det(M),1)
if __name__=='__main__':unittest.main()
