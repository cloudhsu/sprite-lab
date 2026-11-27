"""Add nullable observations and review-attributed axis status; bound v1 unchanged."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    source=BASE/"measure_geometry.py"
    assert sha(source)=="546717e915eb0ffadcef88649295469ccc5c895461830126037844803e757989"
    code=source.read_text(encoding="utf-8")
    changes=[
('''        points = {key: {"xy": transform.native_to_canonical(value["xy"], observed["canvas"][0]),
                        "radius": transform.radius_to_canonical(value["uncertainty_radius_px"], observed["canvas"][0])}
                  for key, value in observed["observed_points"].items()}''',
'''        points = {}
        for key, value in observed["observed_points"].items():
            if value["xy"] is None:
                points[key] = {"xy": None, "radius": None, "status": "UNKNOWN_UNOBSERVABLE"}
            else:
                points[key] = {"xy": transform.native_to_canonical(value["xy"], observed["canvas"][0]),
                               "radius": transform.radius_to_canonical(value["uncertainty_radius_px"], observed["canvas"][0])}'''),
('''        points["grip_axis_proxy"] = {
            "xy": [a + (5 / 11) * (b - a) for a, b in zip(guard["xy"], pommel["xy"])],
            "radius": (6 / 11) * guard["radius"] + (5 / 11) * pommel["radius"],
            "derived": True, "independent_observation": False}''',
'''        if guard["xy"] is not None and pommel["xy"] is not None:
            points["grip_axis_proxy"] = {
                "xy": [a + (5 / 11) * (b - a) for a, b in zip(guard["xy"], pommel["xy"])],
                "radius": (6 / 11) * guard["radius"] + (5 / 11) * pommel["radius"],
                "derived": True, "independent_observation": False}
        else:
            points["grip_axis_proxy"] = {"xy": None, "radius": None, "derived": True,
                "independent_observation": False, "status": "UNKNOWN_UNOBSERVABLE"}'''),
('''            value = distance(points[first]["xy"], points[second]["xy"])''',
'''            if points[first]["xy"] is None or points[second]["xy"] is None:
                measures[name] = {"value": None, "expected": geometry["projected_lengths"][name], "ratio": None,
                    "estimated_interval": None, "permitted_interval": None, "verdict": "UNKNOWN_UNOBSERVABLE", "biological_bone_length": False}
                continue
            value = distance(points[first]["xy"], points[second]["xy"])'''),
('''        shift = [a - b for a, b in zip(geometry["target_points"]["Rshoulder"], points["sleeve_root"]["xy"])]''',
'''        shift = [a - b for a, b in zip(geometry["target_points"]["Rshoulder"], points["sleeve_root"]["xy"])] if points["sleeve_root"]["xy"] is not None else None'''),
('''            before = distance(points[name]["xy"], geometry["target_points"][target])''',
'''            if points[name]["xy"] is None:
                locations[name] = {"raw_error": None, "point_radius": None, "raw_interval_verdict": "UNKNOWN_UNOBSERVABLE",
                    "after_sleeve_translation_error": None, "used_for_fit": False, "independent": name != "grip_axis_proxy"}
                continue
            before = distance(points[name]["xy"], geometry["target_points"][target])'''),
('''            moved = [v + delta for v, delta in zip(points[name]["xy"], shift)]
            after = distance(moved, geometry["target_points"][target])''',
'''            moved = [v + delta for v, delta in zip(points[name]["xy"], shift)] if shift is not None else None
            after = distance(moved, geometry["target_points"][target]) if moved is not None else None'''),
('''        axis_distance = abs((t[0] - p[0]) * (g[1] - p[1]) - (t[1] - p[1]) * (g[0] - p[0])) / distance(p, t)''',
'''        axis_distance = abs((t[0] - p[0]) * (g[1] - p[1]) - (t[1] - p[1]) * (g[0] - p[0])) / distance(p, t) if all(v is not None for v in (g, p, t)) and distance(p, t) > 0 else None
        axis_review = observed.get("weapon_axis", {}).get("status", "UNKNOWN")
        unknown_length = any(item["verdict"].startswith("UNKNOWN") for item in measures.values())
        if unknown_length and observed["production_composite_allowed"]:
            raise ValueError("Unknown necessary length cannot support adoption")'''),
('''            "axis_verdict": "VISUALLY_APPROX_COLLINEAR; uncertainty not certified below3px",''',
'''            "axis_verdict": axis_review if axis_distance is not None else "UNKNOWN_UNOBSERVABLE",
            "axis_verdict_basis": "Actual image review, never hardcoded straight; center distance alone is not uncertainty-certified3px gate",'''),
('''round(v["value"], 2)''','''round(v["value"], 2) if v["value"] is not None else None'''),
('''R025-PROXY-GEOMETRY-v1''','''R025-PROXY-GEOMETRY-v2''')]
    for old,new in changes:
        assert code.count(old)==1,old
        code=code.replace(old,new)
    output=BASE/"measure_geometry_v2.py"
    with output.open("x",encoding="utf-8") as stream:stream.write(code)
    with (BASE/"checks/measurement-amendment.json").open("x",encoding="utf-8") as stream:
        json.dump({"status":"PROPOSED_PENDING_REVIEW", "trigger":"Existing Astra preflight found all-points assumption and fixed straight-axis claim",
            "bound_v1_sha256":sha(source),"v2_sha256":sha(output),"v1_unchanged":True,"generation_inputs_changed":False,
            "changes":"Null landmarks propagate UNKNOWN only to dependent measures; known lengths still computed; axis attributed to actual review; no unknown adoption"},stream,indent=2);stream.write("\n")
    print(json.dumps({"bound_v1_unchanged":True,"v2_sha256":sha(output),"image_calls_in_script":0}))


if __name__=="__main__":main()
