import unittest
from projection_length import conditional_length, weapon_axis


class ProjectionLengthTests(unittest.TestCase):
    def test_known_foreshortened_segment_and_endpoint_uncertainty(self):
        value=conditional_length([0,0,0],[.6,0,.8],[0,0],[60,0],[0,0,1],100,4,2)
        self.assertAlmostEqual(value['q'],.6)
        self.assertAlmostEqual(value['conditional_scene_length'],1)
        self.assertAlmostEqual(value['endpoint_only_interval'][0],.9)
        self.assertAlmostEqual(value['endpoint_only_interval'][1],1.1)

    def test_near_camera_parallel_does_not_claim_recovered_length(self):
        value=conditional_length([0,0,0],[.1,0,1],[0,0],[10,0],[0,0,1],100)
        self.assertEqual(value['status'],'ILL_CONDITIONED')
        self.assertIsNone(value['conditional_scene_length'])

    def test_rigid_axis_and_bend_with_uncertainty(self):
        self.assertEqual(weapon_axis([0,0],[0,100],[0,300],(1,1,1))['status'],'PASS')
        self.assertEqual(weapon_axis([0,0],[0,100],[100,300],(1,1,1))['status'],'FAIL')
        self.assertEqual(weapon_axis([0,0],[0,100],[35,300],(4,4,4))['status'],'REVIEW')


if __name__=='__main__': unittest.main()
