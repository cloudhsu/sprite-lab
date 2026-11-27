"""Comparable observed 2D image features only, after both raw source reviews."""
from pathlib import Path
import json
import hashlib

from contact_core import compare_feature

BASE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text("utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    source=read(BASE/"contracts/source-feature-anchors-v1.json")
    contract=read(BASE/"contracts/trial-v1.json")
    rawreport=read(BASE/"checks/raw-source-report.json")
    result={"id":"R036-CANDIDATE-FEATURES","image_calls":2,"groups":{},"source_alignment":"2D visible-feature support only, no biologicaljoint/contact certification"}
    for group in "AB":
        observed=read(BASE/"reviews"/f"astra-{group}-observations.json")
        assert observed["raw_sha256"]==rawreport["groups"][group]["raw_sha256"]
        assert observed["canvas"]==rawreport["groups"][group]["actual_canvas"]
        assert observed["production_composite_allowed"] is False
        metrics={}
        for key,point in source["feature_points"].items():
            candidate=observed["feature_points"].get(key,{"xy":None,"uncertainty_radius_px":None,"feature_kind":point["feature_kind"]})
            metrics[key]=compare_feature(point,candidate,source["canvas"],observed["canvas"],source["mapping"],contract["criteria"]["position_tolerance_canonical_px"])
        verdicts=[v["verdict"] for v in metrics.values()]
        alignment="FAIL_2D_FEATURE_ALIGNMENT" if "FAIL" in verdicts else "UNKNOWN_2D_FEATURE_ALIGNMENT" if any(v.startswith("UNKNOWN") for v in verdicts) else "SUPPORTED_2D_FEATURE_ALIGNMENT_ONLY"
        disposition=observed["candidate_disposition"]
        state=disposition if disposition.startswith("FAIL") else "FAIL_LOCAL_FEATURE_ALIGNMENT" if alignment.startswith("FAIL") else "LOCAL_VISUAL_SUPPORTED_GEOMETRY_UNKNOWN" if alignment.startswith("UNKNOWN") else "LOCAL_CONTACT_WINDOW_SUPPORTED_ONLY"
        result["groups"][group]={"raw_sha256":observed["raw_sha256"],"feature_metrics":metrics,"alignment":alignment,"overall_candidate_state":state,
            "handedness":observed["handedness"],"visible_grip":observed["visible_grip"],"wrist_continuity":observed["wrist_continuity"],
            "boundary_review":observed["boundary_review"],"AI_candidate_disposition":observed["candidate_disposition"],"production_composite_allowed":False,
            "old_arm_proportion":"UNKNOWN_UNCHANGED","internal_grasp_axis":"UNKNOWN_UNLESS_INDEPENDENTLY_VISIBLE"}
    with (BASE/"checks/feature-report.json").open("x",encoding="utf-8") as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({g:{"alignment":v["alignment"],"AI_disposition":v["AI_candidate_disposition"]} for g,v in result["groups"].items()}))


if __name__=="__main__":main()
