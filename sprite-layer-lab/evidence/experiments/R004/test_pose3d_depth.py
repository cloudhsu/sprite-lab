import unittest
import numpy as np
from pose3d_renderer import render_triangles,camera_project

class DepthBufferTests(unittest.TestCase):
    def test_crossed_slopes_choose_different_near_surface_independent_of_order(self):
        # Two coincident picture triangles have opposing depth slopes.
        # Both meshes must be visible, with the nearest switching at x=5.
        a={'id':1,'group':'a','color':[255,0,0],'vertices':[[1,1,-1],[9,1,1],[1,9,-1]],'faces':[[0,1,2]]}
        b={'id':2,'group':'b','color':[0,255,0],'vertices':[[1,1,1],[9,1,-1],[1,9,1]],'faces':[[0,1,2]]}
        _,za,ia=render_triangles([a,b],lambda p:p.copy(),12,1,[0,0])
        _,zb,ib=render_triangles([b,a],lambda p:p.copy(),12,1,[0,0])
        self.assertEqual(int(ia[2,2]),2)
        self.assertEqual(int(ia[2,6]),1)
        np.testing.assert_array_equal(ia,ib)
        np.testing.assert_array_equal(za,zb)

    def test_unit_camera_axes_and_compass_forward(self):
        for yaw in range(-180,181,45):
            basis=camera_project(np.eye(3),yaw,30)
            np.testing.assert_allclose(basis.T@basis,np.eye(3),atol=1e-14)
        nw=camera_project(np.array([[1,0,0]]),135,30)[0]
        se=camera_project(np.array([[1,0,0]]),-45,30)[0]
        self.assertLess(nw[0],0);self.assertLess(nw[1],0)
        self.assertGreater(se[0],0);self.assertGreater(se[1],0)

if __name__=='__main__':unittest.main()
