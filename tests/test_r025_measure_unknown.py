"""Missing observations stay unknown; source review cannot be replaced by math."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE=Path(__file__).resolve().parents[1]/"sprite-layer-lab/evidence/experiments/R025"


class NullableMeasurementTests(unittest.TestCase):
    def run_case(self, missing=(), bend=False):
        with tempfile.TemporaryDirectory() as directory:
            temp=Path(directory)
            for name in ["contracts","reviews","checks"]:(temp/name).mkdir()
            shutil.copyfile(BASE/"contracts/trial-v2.json",temp/"contracts/trial-v2.json")
            shutil.copyfile(BASE/"viewport.py",temp/"viewport.py")
            shutil.copyfile(BASE/"measure_geometry_v2.py",temp/"measure_geometry_v2.py")
            contract=json.loads((temp/"contracts/trial-v2.json").read_text(encoding="utf-8"))
            target=contract["geometry"]["target_points"]
            canonical={"sleeve_root":target["Rshoulder"],"elbow":target["Relbow"],"wrist_mouth":target["grip_axis_proxy"],
                "palm_center":target["grip_axis_proxy"],"pommel":target["pommel"],"guard":target["guard"],"tip":target["tip"]}
            if bend:canonical["tip"]=[target["tip"][0]+30,target["tip"][1]]
            for group in "AV":
                job=temp/"attempts"/f"R025-SE-F03-RIGHT-{group}-A01";job.mkdir(parents=True)
                raw=job/"raw.png";raw.write_bytes(b"Hash-only synthetic fixture, not an image or generated result")
                space=contract["viewport"][group]
                points={name:{"xy":None if name in missing else [(xy[i]-space["origin"][i]+0.5)*1254/space["side"]-0.5 for i in range(2)],
                    "uncertainty_radius_px":None if name in missing else 1} for name,xy in canonical.items()}
                observed={"raw_sha256":hashlib.sha256(raw.read_bytes()).hexdigest(),"canvas":[1254,1254],"observed_points":points,
                    "production_composite_allowed":False,"verdict":"SYNTHETIC_NOT_ADOPTED", "weapon_axis":{"status":"VISIBLE_BEND" if bend else "UNKNOWN"}}
                (temp/"reviews"/f"astra-{group}-observations.json").write_text(json.dumps(observed),encoding="utf-8")
            run=subprocess.run([sys.executable,str(temp/"measure_geometry_v2.py")],capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            return json.loads((temp/"checks/geometry-report.json").read_text(encoding="utf-8"))

    def test_unobservable_wrist_not_invented_and_other_lengths_still_available(self):
        report=self.run_case(missing=("wrist_mouth",))
        for row in report["groups"].values():
            self.assertIsNone(row["points"]["wrist_mouth"]["xy"])
            self.assertIsNotNone(row["lengths"]["pommel_guard"]["value"])
            self.assertFalse(row["production_composite_allowed"])

    def test_missing_weapon_tip_propagates_only_to_dependent_measure(self):
        report=self.run_case(missing=("tip",))
        for row in report["groups"].values():
            self.assertEqual(row["lengths"]["guard_tip"]["verdict"],"UNKNOWN_UNOBSERVABLE")
            self.assertIsNone(row["lengths"]["guard_tip"]["value"])
            self.assertIsNotNone(row["lengths"]["pommel_guard"]["value"])
            self.assertEqual(row["axis_verdict"],"UNKNOWN_UNOBSERVABLE")

    def test_visible_bend_keeps_actual_review_status(self):
        report=self.run_case(bend=True)
        for row in report["groups"].values():
            self.assertEqual(row["axis_verdict"],"VISIBLE_BEND")
            self.assertGreater(row["axis_center_distance"],3)
            self.assertFalse(row["production_composite_allowed"])
