"""Untouched ARM_HAND sources, canonical projected proxies, separate scope gate."""
from pathlib import Path
import importlib.util
import json

from PIL import Image
from measurement_core import analyze_job, sha

BASE = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text("utf-8"))
spec = importlib.util.spec_from_file_location("r027_existing_eligibility", BASE.parent / "R027/check_assembly_eligibility.py")
eligibility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eligibility)


def validate_source_only_permission(observed):
    for key in ("diagnostic_assembly_allowed", "production_composite_allowed"):
        if observed.get(key) is not False:
            raise ValueError("Source-only trial requires explicit false: " + key)


def main():
    contract = read(BASE / "contracts/trial-v1.json")
    report = {"id": "R030-ARM-GEOMETRY-v1", "groups": {}, "image_calls": 0, "same_cached_observations": True}
    for group in "AB":
        job = BASE / "attempts" / f"R030-SE-F03-ARM_HAND-{group}-A01"
        raw = job / "raw.png"; annotation = BASE / "reviews" / f"astra-{group}-observations.json"
        observed = read(annotation)
        validate_source_only_permission(observed)
        with Image.open(raw) as im:
            assert list(im.size) == observed["canvas"], "Native annotation canvas mismatch"
        assert observed["raw_sha256"] == sha(raw)
        mapping = contract["coordinate_mapping"][group]
        row = analyze_job("ARM_HAND", observed, contract, mapping)
        gates = eligibility.check_job("ARM_HAND", row, observed, contract)
        gates["gates"]["continuous_forearm_wrist_hand_review"] = observed.get("arm_wrist_hand_continuity", {}).get("status") == "SUPPORTED_CONTINUITY"
        gates["eligible_for_zero_transform_diagnostic"] = False
        row.update(raw_sha256=sha(raw), annotation_sha256=sha(annotation), coordinate_mapping=mapping, supplementary=gates,
            technical_support_excluding_trial_permission=all(v for k, v in gates["gates"].items() if k != "source_review_explicit"),
            source_permission="SOURCE_ONLY_TRIAL_NO_ASSEMBLY", actual_hand_weapon_contact="NOT_TESTED", biological_bones="NOT_CERTIFIED")
        report["groups"][group] = row
    (BASE / "checks/geometry-report.json").write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode())
    print(json.dumps({g: {"scale": r["scale_verdict"], "hand": r["handedness_status"], "technical_source_support": r["technical_support_excluding_trial_permission"]} for g, r in report["groups"].items()}))


if __name__ == "__main__":
    main()
