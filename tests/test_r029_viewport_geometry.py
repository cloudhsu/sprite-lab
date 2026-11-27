"""Known canonical geometry stays invariant across declared viewports."""
from pathlib import Path
import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from PIL import Image

SOURCE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R029"
sys.path.insert(0,str(SOURCE))
import measurement_core as core
import measure_weapons as wrapper
sys.path.pop(0)
spec=importlib.util.spec_from_file_location("r029_hold_closer",SOURCE/"close_hold.py")
closer=importlib.util.module_from_spec(spec);spec.loader.exec_module(closer)


class ViewportGeometryTests(unittest.TestCase):
    def setUp(self):
        self.contract={"geometry":{"projected_lengths":{"shoulder_to_elbow_proxy":1,"elbow_to_grip_proxy":1,"pommel_guard":40,"guard_tip":160},
            "target_points":{"pommel":[480,400],"guard":[480,360],"tip":[480,200],"grip_axis_proxy":[480,360+200/11]}},
            "criteria":{"projected_length_relative_tolerance":.15,"position_tolerance_norm1024_px":12,"hilt_blade_collinearity_norm1024_px":3}}
        self.a={"origin":[0,0],"side":1024};self.b={"origin":[288,128],"side":352}

    def native(self,mapping,radius=3):
        points={}
        for name in ("pommel","guard","tip"):
            canonical=self.contract["geometry"]["target_points"][name]
            points[name]={"xy":[(v+.5-o)*1254/mapping["side"]-.5 for v,o in zip(canonical,mapping["origin"])],"uncertainty_radius_px":radius}
        return {"canvas":[1254,1254],"observed_points":points,"weapon_axis":{"status":"VISUALLY_APPROX_COLLINEAR"},
            "material_boundary_guard_side":{"xy":points["pommel"]["xy"],"uncertainty_radius_px":radius},"diagnostic_assembly_allowed":False,"production_composite_allowed":False}

    def test_known_40_and_160_lengths_and_zero_position_survive_crop(self):
        for mapping in (self.a,self.b):
            row=core.analyze_job("WEAPON",self.native(mapping),self.contract,mapping)
            self.assertAlmostEqual(row["lengths"]["pommel_guard"]["value"],40)
            self.assertAlmostEqual(row["lengths"]["guard_tip"]["value"],160)
            self.assertLess(row["locations"]["pommel"]["error"],1e-10)
            self.assertEqual(row["handedness_status"],"NOT_APPLICABLE_WEAPON")

    def test_native_precision_changes_uncertainty_not_canonical_geometry(self):
        a=core.analyze_job("WEAPON",self.native(self.a),self.contract,self.a)
        b=core.analyze_job("WEAPON",self.native(self.b),self.contract,self.b)
        self.assertAlmostEqual(b["points"]["pommel"]["radius"]/a["points"]["pommel"]["radius"],352/1024)
        self.assertAlmostEqual(a["lengths"]["pommel_guard"]["value"],b["lengths"]["pommel_guard"]["value"])
        self.assertEqual(b["lengths"]["shoulder_to_elbow_proxy"]["verdict"],"NOT_APPLICABLE_SINGLE_SOURCE")

    def test_unknown_cap_center_cannot_be_filled_with_visible_seam(self):
        obs=self.native(self.b);obs["observed_points"]["pommel"]={"xy":None,"uncertainty_radius_px":None}
        row=core.analyze_job("WEAPON",obs,self.contract,self.b)
        self.assertIsNone(row["points"]["pommel"]["xy"])
        self.assertEqual(row["lengths"]["pommel_guard"]["verdict"],"UNKNOWN_UNOBSERVABLE")
        self.assertEqual(row["lengths"]["guard_tip"]["verdict"],"PASS_PROXY_INTERVAL_ONLY")
        self.assertEqual(row["scale_verdict"],"UNKNOWN_SOURCE_SCALE")

    def test_invalid_viewport_cannot_be_used(self):
        with self.assertRaisesRegex(ValueError,"Invalid fixed viewport"):
            core.analyze_job("WEAPON",self.native(self.b),self.contract,{"origin":[288,128],"side":0})

    def test_halfpixel_roundtrip_for_actual_native_sizes(self):
        for width in (1024,1254):
            for mapping in (self.a,self.b):
                target=[485.72,379.65]
                native=[(v+.5-o)*width/mapping["side"]-.5 for v,o in zip(target,mapping["origin"])]
                restored=wrapper.map_point(native,mapping,width)
                for expected,actual in zip(target,restored):self.assertAlmostEqual(actual,expected)

    def test_annotation_canvas_must_match_actual_file(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/"synthetic.png";Image.new("RGBA",(8,8)).save(p)
            wrapper.validate_canvas(p,{"canvas":[8,8]})
            with self.assertRaisesRegex(ValueError,"Annotation canvas"):
                wrapper.validate_canvas(p,{"canvas":[16,16]})

    def test_close_pair_uses_actual_previous_round_anchor(self):
        with tempfile.TemporaryDirectory() as temp:
            app=Path(temp);base=app/"evidence/experiments/R029";(app/"runtime").mkdir();(base/"contracts").mkdir(parents=True)
            original={"active":True,"reason":"Keep this unchanged","allowed_trial_jobs":{"legacy":{"keep":True}},"completed_trial_jobs":["R028-SE-F03-WEAPON-B-A01"]}
            original_bytes=(json.dumps(original,indent=2)+"\n").replace("\n","\r\n").encode();(base/"contracts/hold-before-R029.json").write_bytes(original_bytes)
            state=copy.deepcopy(original);names=[]
            for group in "AB":
                job=base/"attempts"/f"R029-SE-F03-WEAPON-{group}-A01";job.mkdir(parents=True);names.append(job.name)
                raw=job/"raw.png";raw.write_bytes(b"Synthetic exact mapped artifact")
                (job/"selected-execution-evidence.json").write_text(json.dumps({"actual_image_calls":1,"artifact_byte_identity":True,"actual_packet_equals_authored":True,"raw_sha256":closer.sha(raw)}))
                state["allowed_trial_jobs"][job.name]={"preflight":"fixture"}
            (app/"runtime/generation-hold.json").write_text(json.dumps(state))
            old_base,old_app=closer.BASE,closer.APP;closer.BASE,closer.APP=base,app
            try:closer.main()
            finally:closer.BASE,closer.APP=old_base,old_app
            after=(app/"runtime/generation-hold.json").read_bytes();value=json.loads(after)
            self.assertEqual(value["allowed_trial_jobs"],original["allowed_trial_jobs"])
            self.assertEqual(value["completed_trial_jobs"],["R028-SE-F03-WEAPON-B-A01",*names])
            self.assertTrue(value["active"])
            expected=original_bytes.replace(b'"R028-SE-F03-WEAPON-B-A01"',b'"R028-SE-F03-WEAPON-B-A01",\r\n    "R029-SE-F03-WEAPON-A-A01",\r\n    "R029-SE-F03-WEAPON-B-A01"')
            self.assertEqual(after,expected)


if __name__=="__main__":unittest.main()
