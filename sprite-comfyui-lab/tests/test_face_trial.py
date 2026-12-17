"""Fixed mask/crop contracts for the R004 two-route composition."""
from pathlib import Path
import json
import unittest
import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[1]/'research/experiments/R004'

class FaceTrialContractTests(unittest.TestCase):
    def test_crop_support_matches_global_and_independent_expected(self):
        full=np.array(Image.open(BASE/'inputs/full.png'))
        head=np.array(Image.open(BASE/'inputs/head.png'))
        self.assertTrue(np.array_equal(head,full[8:136,184:312]))
        mask=np.array(Image.open(BASE/'inputs/mask-full.png'))>0
        small=np.array(Image.open(BASE/'inputs/mask-head.png'))>0
        restored=np.zeros_like(mask);restored[8:136,184:312]=small
        self.assertTrue(np.array_equal(mask,restored));self.assertGreater(int(mask.sum()),100)
        expected=full.copy();expected[mask]=(31,223,87)
        self.assertTrue(np.array_equal(expected,np.array(Image.open(BASE/'inputs/expected-color.png'))))

    def test_exact_same_prompt_distinct_reference_window(self):
        packets=[json.loads((BASE/'attempts'/('COMFY-R004-FACE-'+g+'01')/'tool-packet.json').read_bytes()) for g in 'AB']
        self.assertEqual(packets[0]['prompt'],packets[1]['prompt'])
        for packet,name in zip(packets,['full.png','head.png']):
            self.assertIs(packet['transparent_background'],False)
            self.assertEqual(packet['referenced_image_paths'],[str(BASE/'inputs'/name)])

    def test_compositor_uses_red_mask_and_fixed_origin(self):
        for group,origin in [('A',(0,0)),('B',(184,8))]:
            for prefix in ['CAL-IDENTITY-','CAL-COLOR-','COMPOSITE-']:
                graph=json.loads((BASE/'comfy'/(prefix+group)/'api.json').read_bytes())
                self.assertEqual(graph['4']['inputs'],{'image':['3',0],'channel':'red'})
                self.assertEqual(graph['5']['inputs']['mask'],['4',0])
                self.assertEqual((graph['5']['inputs']['x'],graph['5']['inputs']['y']),origin)
                self.assertIs(graph['5']['inputs']['resize_source'],False)
                self.assertEqual(set(n['class_type'] for n in graph.values()),{'LoadImage','ImageToMask','ImageCompositeMasked','SaveImage'})

if __name__=='__main__':unittest.main()
