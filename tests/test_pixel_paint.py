from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprite-pixel-lab/tools'))
from pixel_paint import render

class NativePaintTests(unittest.TestCase):
    def source(self):return {'canvas':[8,8],'palette':{'a':[10,20,30,255],'b':[90,80,70,255]},'layers':[
        {'id':'back','operations':[{'stage':1,'tool':'rect','color':'a','box':[1,1,5,5]}]},
        {'id':'front','operations':[{'stage':2,'tool':'rect','color':'b','box':[2,2,4,4]}]}]}

    def test_layer_order_is_preserved(self):
        im,_=render(self.source());self.assertEqual(im.getpixel((3,3)),(90,80,70,255));self.assertEqual(im.getpixel((1,1)),(10,20,30,255))

    def test_stage_does_not_include_future_paint(self):
        im,_=render(self.source(),1);self.assertEqual(im.getpixel((3,3)),(10,20,30,255));self.assertEqual(im.getpixel((0,0)),(0,0,0,0))

    def test_erase_reveals_lower_layer_without_punching_it(self):
        s=self.source();s['layers'][1]['operations'].append({'stage':3,'tool':'erase','color':'b','box':[3,3,3,3]})
        im,_=render(s);self.assertEqual(im.getpixel((3,3)),(10,20,30,255));self.assertEqual(im.getpixel((2,2)),(90,80,70,255))

    def test_replay_does_not_mutate_editable_source(self):
        import json
        s=self.source();before=json.dumps(s,sort_keys=True);a,_=render(s);b,_=render(s)
        self.assertEqual(a.tobytes(),b.tobytes());self.assertEqual(json.dumps(s,sort_keys=True),before)

    def test_unrecognized_tool_fails(self):
        s=self.source();s['layers'][0]['operations'][0]['tool']='smooth-resize'
        with self.assertRaises(ValueError):render(s)

if __name__=='__main__':unittest.main()
