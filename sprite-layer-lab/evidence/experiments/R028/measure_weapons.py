"""Use frozen R027 geometry/uncertainty functions, keeping center and seam distinct."""
from pathlib import Path
import hashlib
import importlib.util
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value


def main():
    measure=module("frozen_r027_measure",BASE.parent/"R027/measure_parts.py")
    gates=module("frozen_r027_gates",BASE.parent/"R027/check_assembly_eligibility.py")
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text("utf-8"))
    result={"id":"R028-WEAPON-GEOMETRY-v1","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
        "observation_addendum_sha256":sha(BASE/"contracts/observation-addendum-v1.json"),"groups":{},
        "implementation_sources":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [BASE.parent/"R027/measure_parts.py",BASE.parent/"R027/check_assembly_eligibility.py"]],
        "scope":"Same native observations and estimated radial uncertainties; not statistical confidence or final-art acceptance"}
    for group in "AB":
        raw=BASE/"attempts"/f"R028-SE-F03-WEAPON-{group}-A01/raw.png";p=BASE/"reviews"/f"astra-{group}-observations.json"
        obs=json.loads(p.read_text("utf-8"));assert sha(raw)==obs["raw_sha256"]
        row=measure.analyze_job("WEAPON",obs,contract);row.update(group=group,raw_sha256=sha(raw),annotation_sha256=sha(p))
        row["source_evidence_gate"]=gates.check_job("WEAPON",row,obs,contract)
        boundary=obs.get("material_boundary_guard_side",{"xy":None,"uncertainty_radius_px":None})
        if boundary["xy"] is None:
            row["secondary_material_boundary"]={"xy":None,"radius":None,"status":"UNKNOWN_UNOBSERVABLE","primary_endpoint":False}
        else:
            radius=boundary["uncertainty_radius_px"]
            if radius is None or radius<0:raise ValueError("Observed boundary requires nonnegative uncertainty")
            canonical={"xy":[(v+.5)*row["factor"]-.5 for v in boundary["xy"]],"radius":radius*row["factor"]}
            # This distance is a diagnostic, never used to replace the endcap-center gate.
            import math
            row["secondary_material_boundary"]={**canonical,"distance_to_original_pommel_target":math.dist(canonical["xy"],contract["geometry"]["target_points"]["pommel"]),
                "primary_endpoint":False,"gate":"NOT_APPLICABLE_SECONDARY_DIAGNOSTIC","meaning":"Guard-facing seam, not cap center or its distal edge"}
        row["final_art_adoption"]="NOT_PERFORMED_CAP_SOURCE_TRIAL_ONLY"
        result["groups"][group]=row
    with (BASE/"checks/geometry-report.json").open("x",encoding="utf-8") as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({g:r["scale_verdict"] for g,r in result["groups"].items()}))


if __name__=="__main__":main()
