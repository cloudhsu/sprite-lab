"""Supplement omitted grip positions and require evidence before diagnostic use.

Does not modify the generation-bound v1 measurer. An eligible source is only
eligible for an identity-transform diagnostic, never accepted character artwork.
"""
from pathlib import Path
import hashlib
import json
import math

BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def axis_bound(points,threshold):
    if any(points.get(k,{}).get("xy") is None for k in ("pommel","guard","tip")):
        return {"verdict":"UNKNOWN_UNOBSERVABLE","upper_bound":None}
    p,g,t=[points[k] for k in ("pommel","guard","tip")]
    length=math.dist(p["xy"],t["xy"])
    if length<=p["radius"]+t["radius"]:
        return {"verdict":"UNKNOWN_DEGENERATE_ENDPOINTS","upper_bound":None}
    delta=[b-a for a,b in zip(p["xy"],t["xy"])]
    fraction=sum((v-a)*d for v,a,d in zip(g["xy"],p["xy"],delta))/(length*length)
    center=abs(delta[0]*(g["xy"][1]-p["xy"][1])-delta[1]*(g["xy"][0]-p["xy"][0]))/length
    upper=center+g["radius"]+abs(1-fraction)*p["radius"]+abs(fraction)*t["radius"]
    # Pick the same affine point on every perturbed endpoint line. Triangle
    # inequality gives this conservative upper bound, conditional on AI radii.
    result={"center_distance":center,"guard_projection_fraction":fraction,"upper_bound":upper,"threshold":threshold,
        "basis":"d0+rG+abs(1-t)*rP+abs(t)*rT, conditional on proxy points/radial estimates; not statistical confidence or whole-blade rigidity"}
    result["verdict"]="PASS_PROXY_AXIS_BOUND_ONLY" if 0<=fraction<=1 and upper<=threshold else "UNKNOWN_NOT_CERTIFIED"
    return result


def position(point,target,tolerance):
    if point.get("xy") is None:return {"error":None,"verdict":"UNKNOWN_UNOBSERVABLE"}
    distance=math.dist(point["xy"],target);radius=point["radius"]
    state="PASS_PROXY_INTERVAL_ONLY" if distance+radius<=tolerance else "FAIL" if distance-radius>tolerance else "UNKNOWN_THRESHOLD_OVERLAP"
    return {"error":distance,"radius":radius,"tolerance":tolerance,"verdict":state,"fitted":False}


def check_job(key,row,observed,contract):
    points=row["points"];tolerance=contract["criteria"]["position_tolerance_norm1024_px"]
    target=contract["geometry"]["target_points"]
    required={"FULL":{"sleeve_root":"Rshoulder","elbow":"Relbow","grip_axis_proxy":"grip_axis_proxy","pommel":"pommel","guard":"guard","tip":"tip"},
        "ARM_HAND":{"sleeve_root":"Rshoulder","elbow":"Relbow"},"WEAPON":{"pommel":"pommel","guard":"guard","tip":"tip","grip_axis_proxy":"grip_axis_proxy"}}[key]
    locations={k:position(points.get(k,{"xy":None}),target[v],tolerance) for k,v in required.items()}
    gates={"source_review_explicit":row["diagnostic_assembly_allowed_from_review"],
        "applicable_length_intervals":row["scale_verdict"]=="PASS_PROXY_LENGTHS_ONLY",
        "required_positions":all(v["verdict"]=="PASS_PROXY_INTERVAL_ONLY" for v in locations.values()),
        "2D_finish":observed.get("style",{}).get("status")=="SUPPORTED_2D_LINE_FLAT_CEL",
        "complete_source":observed.get("completeness")=="SUPPORTED_COMPLETE_COMPONENT",
        "no_extra_parts_explicit":observed.get("extra_body_head_armor_or_hand_visible") is False}
    optional_grasp={"verdict":"NOT_APPLICABLE_WEAPON"}
    if key!="WEAPON":
        gates["RIGHT_supported"]=row["handedness_status"]=="RIGHT_SUPPORTED"
        gates["attachment_locatable"]=observed.get("sleeve_root_independently_locatable") is True
    if key=="ARM_HAND":
        gates["no_unwanted_weapon_explicit"]=observed.get("unwanted_weapon_visible") is False
        gates["grasp_posture_supported"]=observed.get("grasp_posture",{}).get("status")=="SUPPORTED_GRASP_POSTURE"
        optional_grasp=position(points.get("grasp_axis_observed",{"xy":None}),target["grip_axis_proxy"],tolerance)
        if optional_grasp["verdict"]!="UNKNOWN_UNOBSERVABLE":
            gates["observed_optional_grasp_position"]=optional_grasp["verdict"]=="PASS_PROXY_INTERVAL_ONLY"
        axis={"verdict":"NOT_APPLICABLE_SINGLE_SOURCE"}
    else:
        axis=axis_bound(points,contract["criteria"]["hilt_blade_collinearity_norm1024_px"])
        gates["axis_proxy_bound"]=axis["verdict"]=="PASS_PROXY_AXIS_BOUND_ONLY"
        gates["visual_axis_review"]=row["axis_status_from_review"] in ("VISUALLY_APPROX_COLLINEAR","SUPPORTED_STRAIGHT")
    return {"role":key,"eligible_for_zero_transform_diagnostic":all(gates.values()),"gates":gates,"required_locations":locations,
        "optional_grasp_location":optional_grasp,"axis_proxy_bound":axis,
        "not_claimed":["source art acceptance","actual grasp/contact from mixed endpoints","anatomical wrist target","3D reachability"],"unknown_is_not_pass":True}


def main():
    report=json.loads((BASE/"checks/source-geometry-report.json").read_text(encoding="utf-8"))
    contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))
    result={"id":"R027-ZERO-TRANSFORM-DIAGNOSTIC-ELIGIBILITY-v1","scope":"Additional evidence gate, not final acceptance; generation-bound measurer unchanged",
        "source_report_sha256":sha(BASE/"checks/source-geometry-report.json"),"jobs":{}}
    for key,row in report["jobs"].items():
        p=BASE/"reviews"/f"astra-{key}-observations.json"
        assert sha(p)==row["annotation_sha256"]
        result["jobs"][key]=check_job(key,row,json.loads(p.read_text(encoding="utf-8")),contract)
    result["group_B_eligible"]=all(result["jobs"][key]["eligible_for_zero_transform_diagnostic"] for key in ("ARM_HAND","WEAPON"))
    result["group_B_contact_status"]="NOT_RUN_REQUIRES_ACTUAL_DIAGNOSTIC_COMPOSITE_AND_REVIEW"
    with (BASE/"checks/assembly-eligibility.json").open("x",encoding="utf-8") as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({"group_B_eligible":result["group_B_eligible"],"new_image_calls":0}))


if __name__=="__main__":main()
