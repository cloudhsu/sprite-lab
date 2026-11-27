"""Applicable source metrics differ from unobserved anatomy or future assembly."""
from pathlib import Path
import importlib.util
import json
import unittest

BASE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R027"
spec=importlib.util.spec_from_file_location("r027_measure",BASE/"measure_parts.py")
measure=importlib.util.module_from_spec(spec);spec.loader.exec_module(measure)


class SourceRoleMeasurementTests(unittest.TestCase):
    def setUp(self):
        self.contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))

    def observation(self,key):
        targets=self.contract["geometry"]["target_points"]
        point_map={"sleeve_root":targets["Rshoulder"],"elbow":targets["Relbow"],"wrist_mouth":targets["grip_axis_proxy"],"palm_center":targets["grip_axis_proxy"],
            "grasp_axis_observed":targets["grip_axis_proxy"],"pommel":targets["pommel"],"guard":targets["guard"],"tip":targets["tip"]}
        points={k:{"xy":[(x+0.5)*1254/1024-0.5 for x in point_map[k]],"uncertainty_radius_px":1} for k in measure.REQUIRED[key]}
        return {"canvas":[1254,1254],"observed_points":points,"handedness":{"status":"RIGHT_SUPPORTED"},"weapon_axis":{"status":"VISUALLY_APPROX_COLLINEAR"},
            "production_composite_allowed":False,"diagnostic_assembly_allowed":False,"verdict":"SYNTHETIC_FIXTURE_NOT_ADOPTED"}

    def test_armhand_has_no_weapon_chain_measurement(self):
        obs=self.observation("ARM_HAND");obs["observed_points"]["grasp_axis_observed"]={"xy":None,"uncertainty_radius_px":None}
        row=measure.analyze_job("ARM_HAND",obs,self.contract)
        self.assertEqual(row["lengths"]["elbow_to_grip_proxy"]["verdict"],"NOT_APPLICABLE_SINGLE_SOURCE")
        self.assertIsNone(row["points"]["grip_axis_proxy"]["xy"])
        self.assertEqual(row["points"]["grasp_axis_observed"]["status"],"UNKNOWN_UNOBSERVABLE")
        self.assertEqual(row["scale_verdict"],"PASS_PROXY_LENGTHS_ONLY")

    def test_weapon_does_not_acquire_unknown_hand_failure(self):
        row=measure.analyze_job("WEAPON",self.observation("WEAPON"),self.contract)
        self.assertEqual(row["handedness_status"],"NOT_APPLICABLE_WEAPON")
        self.assertEqual(row["lengths"]["shoulder_to_elbow_proxy"]["verdict"],"NOT_APPLICABLE_SINGLE_SOURCE")
        self.assertEqual(row["scale_verdict"],"PASS_PROXY_LENGTHS_ONLY")

    def test_missing_tip_keeps_hilt_measurement(self):
        obs=self.observation("WEAPON");obs["observed_points"]["tip"]={"xy":None,"uncertainty_radius_px":None}
        row=measure.analyze_job("WEAPON",obs,self.contract)
        self.assertEqual(row["lengths"]["guard_tip"]["verdict"],"UNKNOWN_UNOBSERVABLE")
        self.assertIsNotNone(row["lengths"]["pommel_guard"]["value"])
        self.assertEqual(row["axis_status_from_review"],"UNKNOWN_UNOBSERVABLE")

    def test_full_guide_roundtrip_preserves_all_projected_lengths(self):
        row=measure.analyze_job("FULL",self.observation("FULL"),self.contract)
        for result in row["lengths"].values():self.assertAlmostEqual(result["value"],result["expected"],delta=0.02)
        self.assertEqual(row["cross_source_grip_measurement"],"NOT_RUN_SOURCE_GATE; only after actual zero-transform group diagnostic")

    def test_unknown_hand_cannot_authorize_diagnostic(self):
        obs=self.observation("ARM_HAND");obs["handedness"]["status"]="UNKNOWN";obs["diagnostic_assembly_allowed"]=True
        with self.assertRaisesRegex(ValueError,"hand cannot authorize"):
            measure.analyze_job("ARM_HAND",obs,self.contract)

    def test_known_scale_failure_cannot_authorize_assembly(self):
        obs=self.observation("WEAPON");obs["observed_points"]["tip"]["xy"][1]-=400;obs["diagnostic_assembly_allowed"]=True
        with self.assertRaisesRegex(ValueError,"necessary length"):
            measure.analyze_job("WEAPON",obs,self.contract)

    def test_missing_axis_review_not_filled_with_straight(self):
        obs=self.observation("WEAPON");del obs["weapon_axis"]
        row=measure.analyze_job("WEAPON",obs,self.contract)
        self.assertEqual(row["axis_status_from_review"],"UNKNOWN")
