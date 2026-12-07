"""Role-specific projected proxies: inapplicable, unobservable and reviewed differ."""
from pathlib import Path
import hashlib
import json
import math

BASE=Path(__file__).resolve().parent
JOBS={"FULL":"R027-SE-F03-FULL-A01","ARM_HAND":"R027-SE-F03-ARM_HAND-B01","WEAPON":"R027-SE-F03-WEAPON-B01"}
REQUIRED={"FULL":["sleeve_root","elbow","wrist_mouth","palm_center","pommel","guard","tip"],
    "ARM_HAND":["sleeve_root","elbow","wrist_mouth","palm_center","grasp_axis_observed"],"WEAPON":["pommel","guard","tip"]}
MEASURES={"shoulder_to_elbow_proxy":("sleeve_root","elbow"),"elbow_to_grip_proxy":("elbow","grip_axis_proxy"),
    "pommel_guard":("pommel","guard"),"guard_tip":("guard","tip")}
APPLICABLE={"FULL":list(MEASURES),"ARM_HAND":["shoulder_to_elbow_proxy"],"WEAPON":["pommel_guard","guard_tip"]}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def verdict(low,high,allowed):
    if high<allowed[0] or low>allowed[1]:return "FAIL"
    if low>=allowed[0] and high<=allowed[1]:return "PASS_PROXY_INTERVAL_ONLY"
    return "UNKNOWN_THRESHOLD_OVERLAP"


def analyze_job(key,observed,contract):
    if key not in JOBS:raise ValueError("Unknown source role")
    width,height=observed["canvas"]
    if width!=height or width<=0:raise ValueError("Square native source required")
    factor=1024/width
    points={}
    for name in REQUIRED[key]:
        value=observed["observed_points"].get(name,{"xy":None,"uncertainty_radius_px":None})
        if value["xy"] is None:
            points[name]={"xy":None,"radius":None,"status":"UNKNOWN_UNOBSERVABLE"}
        else:
            if value["uncertainty_radius_px"] is None or value["uncertainty_radius_px"]<0:raise ValueError("Observed point needs nonnegative uncertainty")
            points[name]={"xy":[(v+0.5)*factor-0.5 for v in value["xy"]],"radius":value["uncertainty_radius_px"]*factor,"status":"OBSERVED_IMAGE_PROXY"}
    if key in ("FULL","WEAPON"):
        g,p=points["guard"],points["pommel"]
        if g["xy"] is not None and p["xy"] is not None:
            points["grip_axis_proxy"]={"xy":[a+(5/11)*(b-a) for a,b in zip(g["xy"],p["xy"])],
                "radius":(6/11)*g["radius"]+(5/11)*p["radius"],"derived":True,"independent_observation":False,"status":"DERIVED_FROM_WEAPON_ENDPOINTS"}
        else:points["grip_axis_proxy"]={"xy":None,"radius":None,"status":"UNKNOWN_UNOBSERVABLE","derived":True,"independent_observation":False}
    else:
        points["grip_axis_proxy"]={"xy":None,"radius":None,"status":"NOT_APPLICABLE_SINGLE_SOURCE",
            "reason":"No weapon endpoints inARM_HAND; optional grasp observation not substituted for weapon-derived proxy"}
    lengths={}
    targets=contract["geometry"]["projected_lengths"]
    tolerance=contract["criteria"]["projected_length_relative_tolerance"]
    for name,(first,second) in MEASURES.items():
        row={"value":None,"expected":targets[name],"ratio":None,"estimated_interval":None,"permitted_interval":None,"biological_bone_length":False}
        if name not in APPLICABLE[key]:row["verdict"]="NOT_APPLICABLE_SINGLE_SOURCE"
        elif points[first]["xy"] is None or points[second]["xy"] is None:row["verdict"]="UNKNOWN_UNOBSERVABLE"
        else:
            distance=math.dist(points[first]["xy"],points[second]["xy"]);radius=points[first]["radius"]+points[second]["radius"]
            allowed=[targets[name]*(1-tolerance),targets[name]*(1+tolerance)];interval=[max(0,distance-radius),distance+radius]
            row.update(value=distance,ratio=distance/targets[name],estimated_interval=interval,permitted_interval=allowed,verdict=verdict(*interval,allowed))
        lengths[name]=row
    locations={}
    names={"sleeve_root":"Rshoulder","elbow":"Relbow","guard":"guard","pommel":"pommel","tip":"tip"}
    for name,target in names.items():
        if name not in points:continue
        if points[name]["xy"] is None:locations[name]={"error":None,"verdict":"UNKNOWN_UNOBSERVABLE"};continue
        error=math.dist(points[name]["xy"],contract["geometry"]["target_points"][target]);r=points[name]["radius"]
        locations[name]={"error":error,"radius":r,"verdict":verdict(max(0,error-r),error+r,[0,contract["criteria"]["position_tolerance_norm1024_px"]]),"used_for_fit":False}
    axis_distance=None;axis_status="NOT_APPLICABLE_SINGLE_SOURCE"
    if key in ("FULL","WEAPON"):
        p,g,t=[points[n]["xy"] for n in ("pommel","guard","tip")]
        if all(v is not None for v in (p,g,t)) and math.dist(p,t)>0:
            axis_distance=abs((t[0]-p[0])*(g[1]-p[1])-(t[1]-p[1])*(g[0]-p[0]))/math.dist(p,t)
            axis_status=observed.get("weapon_axis",{}).get("status","UNKNOWN")
        else:axis_status="UNKNOWN_UNOBSERVABLE"
    applicable=[lengths[n] for n in APPLICABLE[key]]
    failed=any(v["verdict"]=="FAIL" for v in applicable)
    uncertain=any(v["verdict"].startswith("UNKNOWN") for v in applicable)
    scale="FAIL_SOURCE_SCALE" if failed else "UNKNOWN_SOURCE_SCALE" if uncertain else "PASS_PROXY_LENGTHS_ONLY"
    handedness="NOT_APPLICABLE_WEAPON" if key=="WEAPON" else observed.get("handedness",{}).get("status","UNKNOWN")
    diagnostic=observed.get("diagnostic_assembly_allowed",False)
    adoption=observed.get("production_composite_allowed",False)
    if (diagnostic or adoption) and (failed or uncertain):raise ValueError("Unsupported necessary length cannot authorize assembly")
    if key!="WEAPON" and (diagnostic or adoption) and handedness!="RIGHT_SUPPORTED":raise ValueError("Unknown/wrong hand cannot authorize assembly")
    if (diagnostic or adoption) and key in ("FULL","WEAPON") and (axis_status.startswith("UNKNOWN") or axis_status in ("VISIBLE_BEND","FAIL_AXIS")):
        raise ValueError("Unsupported weapon axis cannot authorize assembly")
    return {"job_key":key,"coordinate_space":"CANONICAL1024_FIXED_PIXEL_CENTER_MAP","factor":factor,"points":points,"lengths":lengths,"locations":locations,
        "axis_center_distance":axis_distance,"axis_status_from_review":axis_status,"axis_center_is_not_uncertainty_certificate":True,
        "scale_verdict":scale,"handedness_status":handedness,"source_verdict_from_review":observed.get("verdict","NOT_REVIEWED"),
        "diagnostic_assembly_allowed_from_review":diagnostic,"production_composite_allowed_from_review":adoption,
        "cross_source_grip_measurement":"NOT_RUN_SOURCE_GATE; only after actual zero-transform group diagnostic","translation_applied":False}


def main():
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))
    report={"id":"R027-PART-PROXY-REPORT-v1","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
        "uncertainty":"AI radial estimates, not statistical intervals or biological bone truth","jobs":{}}
    for key,name in JOBS.items():
        obs_path=BASE/"reviews"/f"astra-{key}-observations.json";observed=json.loads(obs_path.read_text(encoding="utf-8"));raw=BASE/"attempts"/name/"raw.png"
        assert sha(raw)==observed["raw_sha256"]
        row=analyze_job(key,observed,contract);row.update(raw_sha256=sha(raw),annotation_sha256=sha(obs_path));report["jobs"][key]=row
    report["candidate_groups"]={"A":{"jobs":["FULL"],"call_cost":1},"B":{"jobs":["ARM_HAND","WEAPON"],"call_cost":2,
        "ready_for_zero_transform_diagnostic":all(report["jobs"][k]["diagnostic_assembly_allowed_from_review"] for k in ("ARM_HAND","WEAPON")),"cross_source_chain":"NOT_RUN_NO_DIAGNOSTIC_COMPOSITE_YET"}}
    with (BASE/"checks/source-geometry-report.json").open("x",encoding="utf-8") as stream:json.dump(report,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({key:row["scale_verdict"] for key,row in report["jobs"].items()}))


if __name__=="__main__":main()
