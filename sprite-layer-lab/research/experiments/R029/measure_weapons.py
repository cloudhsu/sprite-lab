"""Native actual observations use a single contract-defined canonical inverse."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
from PIL import Image
from measurement_core import analyze_job

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def validate_canvas(raw,observed):
    with Image.open(raw) as image:
        if list(image.size)!=observed["canvas"]:raise ValueError("Annotation canvas differs from actual native raw")


def map_point(value,mapping,raw_side):
    return [o+(v+.5)*mapping["side"]/raw_side-.5 for v,o in zip(value,mapping["origin"])]


def main():
    p=BASE.parent/"R027/check_assembly_eligibility.py";spec=importlib.util.spec_from_file_location("r029_frozen_gate",p);gates=importlib.util.module_from_spec(spec);spec.loader.exec_module(gates)
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text("utf-8"))
    result={"id":"R029-WEAPON-GEOMETRY-v1","contract_sha256":sha(BASE/"contracts/trial-v1.json"),"observation_addendum_sha256":sha(BASE/"contracts/observation-addendum-v1.json"),
        "implementation_sources":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [BASE/"measurement_core.py",BASE.parent/"R027/check_assembly_eligibility.py"]],
        "scope":"Canonical1024 fixed inverse, AI radial estimates not statistical confidence; not independent anatomy or final art acceptance","groups":{}}
    for group,mapping in contract["coordinate_mapping"].items():
        raw=BASE/"attempts"/f"R029-SE-F03-WEAPON-{group}-A01/raw.png";p=BASE/"reviews"/f"astra-{group}-observations.json"
        obs=json.loads(p.read_text("utf-8"));assert sha(raw)==obs["raw_sha256"];validate_canvas(raw,obs)
        row=analyze_job("WEAPON",obs,contract,mapping)
        row.update(group=group,coordinate_mapping=mapping,native_canvas=obs["canvas"],raw_sha256=sha(raw),annotation_sha256=sha(p))
        row["source_evidence_gate"]=gates.check_job("WEAPON",row,obs,contract)
        row["technical_support_excluding_trial_permission"]=all(v for k,v in row["source_evidence_gate"]["gates"].items() if k!="source_review_explicit")
        boundary=obs.get("material_boundary_guard_side",{"xy":None,"uncertainty_radius_px":None})
        if boundary["xy"] is None:row["secondary_material_boundary"]={"xy":None,"radius":None,"status":"UNKNOWN_UNOBSERVABLE","primary_endpoint":False}
        else:
            radius=boundary["uncertainty_radius_px"]
            if radius is None or radius<0:raise ValueError("Observed boundary requires uncertainty")
            canonical={"xy":map_point(boundary["xy"],mapping,obs["canvas"][0]),"radius":radius*row["factor"]}
            row["secondary_material_boundary"]={**canonical,"distance_to_original_pommel_target":math.dist(canonical["xy"],contract["geometry"]["target_points"]["pommel"]),
                "primary_endpoint":False,"gate":"NOT_APPLICABLE_SECONDARY_DIAGNOSTIC","meaning":"Guard-facing material seam, not cap center or distal edge"}
        row["final_art_adoption"]="NOT_PERFORMED_WEAPON_SOURCE_TRIAL_ONLY";result["groups"][group]=row
    with (BASE/"checks/geometry-report.json").open("x",encoding="utf-8") as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({g:r["scale_verdict"] for g,r in result["groups"].items()}))


if __name__=="__main__":main()
