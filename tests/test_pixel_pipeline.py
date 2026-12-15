"""Behavioral regression checks: transparent palette aliasing and exposure boundaries."""
from pathlib import Path
import sys
import unittest
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprite-pixel-lab/tools'))
from run_r001 import quantize
from pyxel_player import phase_at
from pyxel_player_a02 import phase_once


class PixelPipelineTests(unittest.TestCase):
    def test_visible_black_never_becomes_transparent(self):
        palette=[0,0x111111]+[0xffffff]*14
        result=quantize(Image.new('RGBA',(1,1),(0,0,0,255)),palette)
        self.assertNotEqual(result.getpixel((0,0)),0)
        self.assertEqual(result.convert('RGBA').getpixel((0,0))[3],255)

    def test_alpha_threshold_preserves_edge_boundary(self):
        pixels=np.array([[[200,100,50,127],[200,100,50,128]]],dtype=np.uint8)
        result=quantize(Image.fromarray(pixels),[0,0xc86432]+[0xffffff]*14)
        self.assertEqual(result.convert('RGBA').getpixel((0,0))[3],0)
        self.assertEqual(result.convert('RGBA').getpixel((1,0))[3],255)

    def test_partial_alpha_outputs_binary_not_blended_palette(self):
        result=quantize(Image.new('RGBA',(3,2),(40,50,60,129)),[0,0x28323c]+[0xffffff]*14)
        self.assertEqual(set(result.getdata()),{1})
        self.assertEqual(set(result.convert('RGBA').getchannel('A').getdata()),{255})

    def test_nonuniform_phase_boundaries(self):
        durations=[90,90,140,65,65,95,110,90]
        self.assertEqual([phase_at(t,durations) for t in [0,89,90,179,180,319,320,384,385,449,450,544,545,654,655,744]],
                         [0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7])

    def test_once_holds_final_while_diagnostic_loop_wraps(self):
        durations=[90,90,140,65,65,95,110,90]
        self.assertEqual(phase_once(745,durations),7)
        self.assertEqual(phase_once(1490,durations),7)
        self.assertEqual(phase_at(745,durations),0)


if __name__=='__main__':unittest.main()
