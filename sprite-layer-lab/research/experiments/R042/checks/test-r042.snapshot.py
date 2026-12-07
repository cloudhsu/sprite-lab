import importlib.util
from pathlib import Path
import unittest
import numpy as np
from PIL import Image

spec=importlib.util.spec_from_file_location('r042_blade_core',Path(__file__).resolve().parents[1]/'sprite-layer-lab/evidence/experiments/R042/blade_core.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

class BladeReplacementControls(unittest.TestCase):
    def test_removed_blade_reveals_original_hair_and_transparent_background(self):
        body=np.zeros((5,5,4),np.uint8);body[2,2]=[220,220,220,255]
        blade=np.zeros_like(body);blade[1:3,2]=[90,90,90,255]
        control=np.asarray(Image.alpha_composite(Image.fromarray(body),Image.fromarray(blade))).copy();control[3,2]=[20,30,40,255]
        mask=np.zeros((5,5),bool);mask[1:3,2]=True
        removed=core.split_slot(control,body,np.zeros_like(body),mask)['final']
        self.assertEqual(removed[2,2].tolist(),[220,220,220,255]);self.assertEqual(removed[1,2].tolist(),[0,0,0,0]);self.assertEqual(removed[3,2].tolist(),[20,30,40,255])
        replay=core.split_slot(control,body,blade,mask)['final'];np.testing.assert_array_equal(replay,control)

    def test_candidate_alpha_is_used_without_normalization_and_sources_unchanged(self):
        body=np.full((3,3,4),[200,200,200,255],np.uint8);control=body.copy();control[0,0]=[17,43,90,91]
        blade=np.zeros_like(body);blade[1,1]=[50,100,150,128];mask=np.zeros((3,3),bool);mask[1,1]=True
        before=[v.copy() for v in (control,body,blade)];out=core.split_slot(control,body,blade,mask)
        self.assertEqual(out['final'][1,1].tolist(),[125,150,175,255]);self.assertEqual(out['blade_slot'][1,1,3],128)
        np.testing.assert_array_equal(out['final'][~mask],control[~mask])
        for a,b in zip(before,(control,body,blade)):np.testing.assert_array_equal(a,b)

    def test_protected_guard_cannot_be_in_slot(self):
        a=np.zeros((3,3,4),np.uint8);m=np.zeros((3,3),bool);m[1,1]=True
        with self.assertRaisesRegex(ValueError,'Protected'):core.split_slot(a,a,a,m,m)

    def test_native_alpha_and_full_square_canvas_required(self):
        with self.assertRaisesRegex(ValueError,'alpha absent'):core.canonical_source(Image.new('RGB',(4,4)),8)
        with self.assertRaisesRegex(ValueError,'Non-square'):core.canonical_source(Image.new('RGBA',(4,5)),8)
        src=Image.new('RGBA',(4,4));src.putpixel((0,0),(50,100,150,128));mapped=core.canonical_source(src,8)
        self.assertEqual(mapped.getpixel((0,0)),(50,100,150,128));self.assertEqual(mapped.getpixel((1,1)),(50,100,150,128));self.assertEqual(mapped.getpixel((2,2)),(0,0,0,0))

    def test_unrepresentable_hidden_RGB_is_refused_not_silently_postfixed(self):
        a=np.zeros((3,3,4),np.uint8);a[0,0]=[7,9,11,0];m=np.zeros((3,3),bool);m[1,1]=True
        with self.assertRaisesRegex(ValueError,'Outside RGBA'):core.split_slot(a,np.zeros_like(a),np.zeros_like(a),m)

    def test_significant_extra_source_must_fail_before_masking(self):
        a=np.zeros((5,5,4),np.uint8);a[0,0]=[90,90,90,40];slot=np.zeros((5,5),bool);slot[2,2]=True
        report=core.candidate_support_report(a,slot,np.zeros_like(slot))
        self.assertFalse(report['support_gate_passed']);self.assertEqual(report['significant_outside_slot_not_root'],1)

    def test_deliberate_root_occlusion_is_separate_from_low_alpha_fringes(self):
        a=np.zeros((5,5,4),np.uint8);a[3,2]=[90,90,90,255];a[1,2]=[90,90,90,39];slot=np.zeros((5,5),bool);slot[2,2]=True;root=np.zeros_like(slot);root[3,2]=True
        report=core.candidate_support_report(a,slot,root)
        self.assertTrue(report['support_gate_passed']);self.assertEqual(report['significant_inside_deliberate_root_occlusion'],1);self.assertEqual(report['low_alpha_outside_slot'],1)

    def test_native_2508_intruder_cannot_disappear_before_extent_gate(self):
        raw=Image.new('RGBA',(2508,2508));raw.putpixel((0,0),(230,90,40,255));mask=np.zeros((1254,1254),bool)
        downsampled=np.asarray(core.canonical_source(raw))
        self.assertTrue(core.candidate_support_report(downsampled,mask,mask)['support_gate_passed'])
        native=core.native_support_report(raw,mask,mask)
        self.assertFalse(native['support_gate_passed']);self.assertEqual(native['significant_outside_slot_not_root'],1)
        self.assertEqual(raw.getpixel((0,0)),(230,90,40,255))

if __name__=='__main__':unittest.main()
