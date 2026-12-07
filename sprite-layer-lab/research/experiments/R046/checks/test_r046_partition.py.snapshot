import importlib.util
from pathlib import Path
import unittest
import numpy as np
from PIL import Image

spec=importlib.util.spec_from_file_location('r046partition',Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R046/partition_core.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class OriginalRGBAOwnership(unittest.TestCase):
    def test_original_values_source_immutability_and_hidden_RGB(self):
        a=np.array([[[150,147,159,253],[90,80,70,0]],[[1,2,3,127],[5,6,7,255]]],dtype=np.uint8);before=a.copy()
        body,cap=m.partition(a,np.array([[255,0],[0,255]],dtype=np.uint8));np.testing.assert_array_equal(a,before)
        np.testing.assert_array_equal(body.astype('uint16')+cap.astype('uint16'),a.astype('uint16'));self.assertEqual(cap[0,0].tolist(),[150,147,159,253]);self.assertEqual(body[0,1].tolist(),[90,80,70,0])

    def test_soft_mask_wrong_shape_and_dtype_refused(self):
        a=np.full((2,2,4),255,dtype=np.uint8)
        for mask in [np.full((2,2),128,dtype=np.uint8),np.full((2,3),255,dtype=np.uint8),np.full((2,2),255,dtype=np.uint16)]:
            with self.subTest(shape=mask.shape,dtype=str(mask.dtype)):
                with self.assertRaises(ValueError):m.partition(a,mask)

    def test_same_layer_position_replays_fractional_alpha_over_existing_RGBA(self):
        a=np.array([[[150,147,159,253],[90,80,70,17]],[[30,20,90,127],[5,6,7,255]]],dtype=np.uint8)
        body,cap=m.partition(a,np.array([[255,0],[255,0]],dtype=np.uint8));background=Image.new('RGBA',(2,2),(20,40,60,111))
        direct=background.copy();direct.alpha_composite(Image.fromarray(a));split=background.copy();split.alpha_composite(Image.fromarray(body));split.alpha_composite(Image.fromarray(cap));np.testing.assert_array_equal(np.asarray(direct),np.asarray(split))

if __name__=='__main__':unittest.main()
