"""A review boolean or centerline alone cannot authorize source-group assembly."""
from pathlib import Path
import importlib.util
import json
import unittest

BASE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R027"


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,BASE/file);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result


measure=module("r027_elig_measure","measure_parts.py")
eligibility=module("r027_eligibility","check_assembly_eligibility.py")


class AdditionalSourceGateTests(unittest.TestCase):
    def setUp(self):
        self.contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))

    def observed(self,key="WEAPON",shift=0,radius=1):
        t=self.contract["geometry"]["target_points"]
        mapping={"sleeve_root":"Rshoulder","elbow":"Relbow","wrist_mouth":"grip_axis_proxy","palm_center":"grip_axis_proxy","grasp_axis_observed":"grip_axis_proxy","pommel":"pommel","guard":"guard","tip":"tip"}
        obs={"canvas":[1254,1254],"observed_points":{k:{"xy":[(v+0.5)*1254/1024-0.5+shift for v in t[mapping[k]]],"uncertainty_radius_px":radius} for k in measure.REQUIRED[key]},
            "handedness":{"status":"RIGHT_SUPPORTED"},"weapon_axis":{"status":"VISUALLY_APPROX_COLLINEAR"},"diagnostic_assembly_allowed":True,"production_composite_allowed":False,
            "style":{"status":"SUPPORTED_2D_LINE_FLAT_CEL"},"completeness":"SUPPORTED_COMPLETE_COMPONENT","extra_body_head_armor_or_hand_visible":False,
            "sleeve_root_independently_locatable":True,"unwanted_weapon_visible":False,"grasp_posture":{"status":"SUPPORTED_GRASP_POSTURE"}}
        return obs

    def test_valid_synthetic_weapon_only_gets_diagnostic_eligibility(self):
        obs=self.observed();row=measure.analyze_job("WEAPON",obs,self.contract);result=eligibility.check_job("WEAPON",row,obs,self.contract)
        self.assertTrue(result["eligible_for_zero_transform_diagnostic"])
        self.assertIn("source art acceptance",result["not_claimed"])

    def test_uniformly_shifted_good_lengths_do_not_pass_missing_grip_location(self):
        obs=self.observed(shift=60);row=measure.analyze_job("WEAPON",obs,self.contract)
        self.assertEqual(row["scale_verdict"],"PASS_PROXY_LENGTHS_ONLY")
        result=eligibility.check_job("WEAPON",row,obs,self.contract)
        self.assertEqual(result["required_locations"]["grip_axis_proxy"]["verdict"],"FAIL")
        self.assertFalse(result["eligible_for_zero_transform_diagnostic"])

    def test_uncertain_axis_upper_bound_is_unknown_not_failure_certificate(self):
        obs=self.observed(radius=3);row=measure.analyze_job("WEAPON",obs,self.contract);result=eligibility.check_job("WEAPON",row,obs,self.contract)
        self.assertEqual(result["axis_proxy_bound"]["verdict"],"UNKNOWN_NOT_CERTIFIED")
        self.assertFalse(result["eligible_for_zero_transform_diagnostic"])

    def test_positive_review_boolean_does_not_replace_style_evidence(self):
        obs=self.observed();del obs["style"];row=measure.analyze_job("WEAPON",obs,self.contract);result=eligibility.check_job("WEAPON",row,obs,self.contract)
        self.assertFalse(result["gates"]["2D_finish"])
        self.assertFalse(result["eligible_for_zero_transform_diagnostic"])

    def test_extra_hand_in_weapon_stops_eligibility(self):
        obs=self.observed();obs["extra_body_head_armor_or_hand_visible"]=True;row=measure.analyze_job("WEAPON",obs,self.contract);result=eligibility.check_job("WEAPON",row,obs,self.contract)
        self.assertFalse(result["gates"]["no_extra_parts_explicit"])
        self.assertFalse(result["eligible_for_zero_transform_diagnostic"])

    def test_axis_guard_outside_segment_does_not_certify(self):
        points={"pommel":{"xy":[0,0],"radius":0},"tip":{"xy":[10,0],"radius":0},"guard":{"xy":[-2,0],"radius":0}}
        self.assertEqual(eligibility.axis_bound(points,3)["verdict"],"UNKNOWN_NOT_CERTIFIED")
