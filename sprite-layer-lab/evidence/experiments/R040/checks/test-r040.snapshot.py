from pathlib import Path
import importlib.util
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'sprite-layer-lab/evidence/experiments/R040'
spec=importlib.util.spec_from_file_location('r040_width',BASE/'width_core.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
spec=importlib.util.spec_from_file_location('r040_actual_projector',BASE/'inputs/projector-used.snapshot.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)


class WidthControls(unittest.TestCase):
    def test_rotated_rectangle_uses_perpendicular_width_not_aabb(self):
        u=np.array([.5,np.sqrt(3)/2]);n=np.array([-u[1],u[0]]);poly=np.array([a*u+b*n for a,b in [(-50,-5),(50,-5),(50,5),(-50,5)]])
        result=w.line_interval(poly,np.zeros(2),u,n);self.assertAlmostEqual(result[1]-result[0],10,places=9)
        self.assertGreater(np.ptp(poly[:,0]),50)

    def test_three_dimensional_edge_on_retains_thickness(self):
        D,W,L=.012,.052,2.;vertices=np.array([[f,r,h] for h in [0,L] for f,r in [(-D/2,-W/2),(D/2,-W/2),(D/2,W/2),(-D/2,W/2)]])
        faces=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]]
        for yaw,expected in [(0,D*100),(90,W*100)]:
            points=p.camera_project(vertices,yaw,30)[:,:2]*100;root=points[:4].mean(0);tip=points[4:].mean(0)
            result=w.projected_section(points,faces,root,tip,.5)
            self.assertAlmostEqual(result['width'],expected,places=9);self.assertTrue(result['convex_hull_matches_single_union'])

    def test_triangle_union_detects_hull_bridge_over_gap(self):
        points=[];faces=[]
        for lo,hi in [(-5,-3),(2,5)]:
            k=len(points);points.extend([[lo,-1],[hi,-1],[hi,1],[lo,1]]);faces.extend([[k,k+1,k+2],[k,k+2,k+3]])
        result=w.projected_section(points,faces,[0,-1],[0,1],.5)
        self.assertIsNone(result['width']);self.assertEqual(len(result['triangle_union_intervals']),2)
        self.assertAlmostEqual(result['triangle_union_covered_length'],5);self.assertFalse(result['convex_hull_matches_single_union'])

    def test_fractional_alpha_uses_declared_threshold_without_255_clamp(self):
        a=np.zeros((128,128),dtype=np.uint8);a[:,64:74]=241;before=a.copy()
        result=w.alpha_section(a,[69,20],[69,100],.5,128,'unique')
        self.assertAlmostEqual(result['width'],11-256/241,places=8);np.testing.assert_array_equal(a,before)

    def test_unique_component_same_line_can_have_origin_outside(self):
        a=np.zeros((128,160),dtype=np.uint8);a[:,64:74]=241
        first=w.alpha_section(a,[69,20],[69,100],.5,128,'unique');second=w.alpha_section(a,[54,20],[54,100],.5,128,'unique')
        self.assertFalse(second['axis_origin_inside']);self.assertAlmostEqual(first['width'],second['width'],places=8)
        final=w.alpha_section(a,[54,20],[54,100],.5,128,'origin');self.assertEqual(final['status'],'UNKNOWN_AXIS_NOT_FOREGROUND')

    def test_shifted_finite_window_must_not_invent_second_edge(self):
        a=np.zeros((128,256),dtype=np.uint8);a[:,64:74]=241
        result=w.alpha_section(a,[112,20],[112,100],.5,128,'unique')
        self.assertIsNone(result['width']);self.assertIn('UNKNOWN_SEARCH_WINDOW_BOUNDARY',[result['negative_status'],result['positive_status']])

    def test_final_attached_hair_leaves_only_unchanged_side_compatible(self):
        a=np.zeros((128,160),dtype=np.uint8);a[:,64:74]=241;b=a.copy();b[:,74:100]=254
        c=w.alpha_section(a,[69,20],[69,100],.5,128,'unique');f=w.alpha_section(b,[69,20],[69,100],.5,128,'origin');result=w.compare_final_edges(c,f)
        states=[result[k]['status'] for k in ['negative','positive']]
        self.assertIn('COMPATIBLE_WITH_COMPONENT_EDGE',states);self.assertIn('UNKNOWN_EXTRA_FOREGROUND_OR_COMPOSITION',states);self.assertIsNone(result['width'])

    def test_unconfirmed_region_and_degenerate_axis_are_not_measured(self):
        a=np.full((128,128),241,dtype=np.uint8)
        result=w.alpha_section(a,[64,20],[64,100],.5,128,'unique',trusted_rect=[60,50,70,70]);self.assertIn('UNKNOWN',result['status'])
        with self.assertRaisesRegex(ValueError,'Unobservable'):w.axis([1,1],[1,1])


if __name__=='__main__':unittest.main()
