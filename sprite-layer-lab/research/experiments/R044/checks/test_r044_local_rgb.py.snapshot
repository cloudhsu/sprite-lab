import importlib.util
from pathlib import Path
import unittest
import numpy as np

spec=importlib.util.spec_from_file_location('r044edge',Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R044/edge_core.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class LocalRGBSafety(unittest.TestCase):
    def test_only_named_rgb_changes_even_with_nonzero_hidden_rgb(self):
        a=np.array([[[180,20,220,127],[11,22,33,255]],[[91,82,73,0],[6,7,8,255]]],dtype=np.uint8);before=a.copy()
        b=m.transfer(a,np.array([[0,0,1,0]]))
        np.testing.assert_array_equal(a,before);np.testing.assert_array_equal(b[:,:,3],a[:,:,3])
        self.assertEqual(b[0,0].tolist(),[11,22,33,127]);np.testing.assert_array_equal(b[1],a[1]);np.testing.assert_array_equal(b[0,1],a[0,1])

    def test_outside_duplicate_transparent_and_weak_donor_refused(self):
        a=np.full((3,3,4),255,dtype=np.uint8);a[2,2,3]=0;a[1,1,3]=100
        for mapping in [[[0,0,3,0]],[[0,0,1,0],[0,0,2,0]],[[2,2,1,0]],[[0,0,1,1]],[[0,0,-1,0]]]:
            with self.subTest(mapping=mapping):
                with self.assertRaises(ValueError):m.transfer(a,np.array(mapping))

    def test_mapping_reads_original_donors_not_prior_edited_output(self):
        a=np.array([[[10,20,30,255],[40,50,60,255],[70,80,90,255]]],dtype=np.uint8)
        b=m.transfer(a,np.array([[0,0,1,0],[1,0,2,0]]))
        self.assertEqual(b[0,0,:3].tolist(),[40,50,60]);self.assertEqual(b[0,1,:3].tolist(),[70,80,90])

    def test_nonintegral_mapping_refused(self):
        with self.assertRaises(ValueError):m.transfer(np.full((2,2,4),255,dtype=np.uint8),np.array([[0.,0.,1.,1.]]))

if __name__=='__main__':unittest.main()
