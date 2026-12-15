import importlib.util
from pathlib import Path
import sys
import unittest
import numpy as np
from PIL import Image,ImageDraw

TOOLS=Path(__file__).resolve().parents[1]/'tools';sys.path.insert(0,str(TOOLS))
import reference_pixels


class ReferencePixelsTests(unittest.TestCase):
    def test_hidden_rgb_does_not_pollute_palette_or_alpha(self):
        im=Image.new('RGBA',(400,400),(255,0,255,0));d=ImageDraw.Draw(im)
        d.rectangle((140,20,259,359),fill=(80,110,180,255));d.rectangle((100,180,139,359),fill=(210,220,230,255))
        result,recipe=reference_pixels.convert(im);a=np.array(result)
        self.assertEqual(result.size,(128,128));self.assertEqual(set(np.unique(a[:,:,3])),{0,255})
        self.assertTrue(np.all(a[a[:,:,3]==0]==0));self.assertFalse(np.any(np.all(a==[255,0,255,255],axis=2)))
        box=result.getbbox();self.assertEqual(box[3],116);self.assertGreaterEqual(box[0],12);self.assertLessEqual(box[2],116)
        self.assertTrue(np.array_equal(a,np.array(reference_pixels.convert(im)[0])))

    def test_whole_subject_fits_without_component_transforms(self):
        im=Image.new('RGBA',(500,300));d=ImageDraw.Draw(im)
        d.rectangle((150,20,320,260),fill='navy');d.line((40,60,40,260),fill='silver',width=9);d.line((40,140,150,140),fill='brown',width=9)
        result,recipe=reference_pixels.convert(im)
        self.assertEqual(recipe['source_alpha_bbox'],[36,20,321,261])
        self.assertEqual(result.getbbox()[3],116);self.assertLessEqual(result.getbbox()[2],116)
        self.assertLessEqual(len({tuple(p)for p in np.array(result).reshape(-1,4)if p[3]}),32)
        self.assertEqual(len(recipe['translation']),2)


if __name__=='__main__':unittest.main()
