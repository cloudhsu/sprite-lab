"""Report precision sufficiency without changing any locked observation or verdict."""
from pathlib import Path
import json

BASE=Path(__file__).resolve().parent


def main():
    report=json.loads((BASE/"checks/feature-report.json").read_text("utf-8"))
    rows={}
    for group,data in report["groups"].items():
        rows[group]={}
        for key,metric in data["feature_metrics"].items():
            radius=metric["source"]["radius"]+metric["candidate"]["radius"]
            rows[group][key]={"combined_annotation_radius_canonical_px":radius,"allowed_error_canonical_px":3,
                "precision_could_ever_support_3px_with_these_fixed_radii":radius<=3,
                "existing_verdict_unchanged":metric["verdict"],
                "interpretation":"If combinedradius>3, even zero centererror cannot satisfy upperbound<=3; this is not proof art is wrong"}
    with (BASE/"checks/precision-budget.json").open("x",encoding="utf-8") as stream:
        json.dump({"status":"DESCRIPTIVE_APPEND_NO_REGRADING","source":"Locked source and candidate native image observations","groups":rows,"radii_targets_or_verdicts_changed":False},stream,indent=2);stream.write("\n")
    print(json.dumps({g:[k for k,v in r.items() if not v["precision_could_ever_support_3px_with_these_fixed_radii"]] for g,r in rows.items()}))


if __name__=="__main__":main()
