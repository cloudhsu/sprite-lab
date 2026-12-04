"""Exact source retention and a single predetermined canvas mapping."""
import unittest
import numpy as np
from PIL import Image
from process_padded_strip import split_columns,map_column

class PaddedStripTests(unittest.TestCase):
    def test_fractional_column_boundaries_reconstruct_every_rgba_byte(self):
        a=np.arange(21*11*4,dtype=np.uint8).reshape(11,21,4);im=Image.fromarray(a);bounds,cols=split_columns(im)
        self.assertEqual(bounds,[i*21//8 for i in range(9)])
        joined=Image.new('RGBA',im.size)
        for i,col in enumerate(cols):joined.paste(col,(bounds[i],0))
        self.assertEqual(joined.tobytes(),im.tobytes());self.assertEqual({c.width for c in cols},{2,3})

    def test_identical_source_content_uses_identical_shared_transform(self):
        a=Image.new('RGBA',(271,724));b=Image.new('RGBA',(272,724))
        for im in [a,b]:im.paste((55,66,77,255),(100,300,110,310))
        x,rx=map_column(a,272);y,ry=map_column(b,272)
        self.assertEqual(x.tobytes(),y.tobytes());self.assertEqual(rx['right_transparent_padding'],1);self.assertEqual(ry['right_transparent_padding'],0)
        self.assertEqual(rx['outside_alpha_ge128'],0);self.assertEqual(ry['outside_alpha_ge128'],0)

    def test_solid_loss_is_reported_instead_of_hidden_by_crop(self):
        im=Image.new('RGBA',(272,724));im.putpixel((100,1),(200,200,200,255));_,r=map_column(im,272)
        self.assertEqual(r['outside_source_pixels'],1);self.assertEqual(r['outside_alpha_ge128'],1)

    def test_soft_loss_is_recorded_separately(self):
        im=Image.new('RGBA',(272,724));im.putpixel((100,1),(200,200,200,1));_,r=map_column(im,272)
        self.assertEqual(r['outside_source_pixels'],1);self.assertEqual(r['outside_max_alpha'],1);self.assertEqual(r['outside_alpha_ge128'],0)

if __name__=='__main__':unittest.main()
