"""Compute fixed-canvas proxy comparisons from retained AI visual annotations.

Uncertainty radii are reviewer estimates, not statistical confidence intervals.
Grip is derived from weapon points; wrist anatomy has no guide target. Source
scale failures are never repaired by fitting a scale or moving individual bones.
"""
from pathlib import Path
import hashlib
import json
import math
from viewport import Viewport

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
distance = lambda a, b: math.dist(a, b)


def interval_verdict(low, high, permitted_low, permitted_high):
    if high < permitted_low or low > permitted_high:
        return "FAIL"
    if low >= permitted_low and high <= permitted_high:
        return "PASS_PROXY_INTERVAL_ONLY"
    return "UNKNOWN_THRESHOLD_OVERLAP"


def main():
    contract = json.loads((BASE / "contracts/trial-v1.json").read_text(encoding="utf-8"))
    geometry = contract["geometry"]
    tol = contract["criteria"]
    report = {"id": "R026-PROXY-GEOMETRY-v1", "coordinate_space": "CANONICAL1024_PREDECLARED_PIXEL_CENTER_INVERSE",
              "contract_sha256": sha(BASE / "contracts/trial-v1.json"),
              "source": "AI visual annotations, expected pose seen; not independent blind measurement",
              "uncertainty": "Conservative sums of estimated point radii; not confidence intervals",
              "actual_wrist_anatomy_target": None, "groups": {}}
    for group in "AE":
        path = BASE / "reviews" / f"astra-{group}-observations.json"
        observed = json.loads(path.read_text(encoding="utf-8"))
        raw = BASE / "attempts" / f"R026-SE-F03-RIGHT-{group}-A01/raw.png"
        assert sha(raw) == observed["raw_sha256"]
        space = contract["coordinate_mapping"][group]
        transform = Viewport(tuple(space["origin"]), space["side"])
        assert observed["canvas"][0] == observed["canvas"][1], "Square raw required"
        factor = space["side"] / observed["canvas"][0]
        points = {}
        for key, value in observed["observed_points"].items():
            if value["xy"] is None:
                points[key] = {"xy": None, "radius": None, "status": "UNKNOWN_UNOBSERVABLE"}
            else:
                points[key] = {"xy": transform.native_to_canonical(value["xy"], observed["canvas"][0]),
                               "radius": transform.radius_to_canonical(value["uncertainty_radius_px"], observed["canvas"][0])}
        guard, pommel = points["guard"], points["pommel"]
        if guard["xy"] is not None and pommel["xy"] is not None:
            points["grip_axis_proxy"] = {
                "xy": [a + (5 / 11) * (b - a) for a, b in zip(guard["xy"], pommel["xy"])],
                "radius": (6 / 11) * guard["radius"] + (5 / 11) * pommel["radius"],
                "derived": True, "independent_observation": False}
        else:
            points["grip_axis_proxy"] = {"xy": None, "radius": None, "derived": True,
                "independent_observation": False, "status": "UNKNOWN_UNOBSERVABLE"}
        measures = {}
        for name, first, second in [
            ("shoulder_to_elbow_proxy", "sleeve_root", "elbow"),
            ("elbow_to_grip_proxy", "elbow", "grip_axis_proxy"),
            ("pommel_guard", "pommel", "guard"), ("guard_tip", "guard", "tip")]:
            if points[first]["xy"] is None or points[second]["xy"] is None:
                measures[name] = {"value": None, "expected": geometry["projected_lengths"][name], "ratio": None,
                    "estimated_interval": None, "permitted_interval": None, "verdict": "UNKNOWN_UNOBSERVABLE", "biological_bone_length": False}
                continue
            value = distance(points[first]["xy"], points[second]["xy"])
            uncertainty = points[first]["radius"] + points[second]["radius"]
            expected = geometry["projected_lengths"][name]
            low, high = max(0, value - uncertainty), value + uncertainty
            permitted = [expected * (1 - tol["projected_length_relative_tolerance"]), expected * (1 + tol["projected_length_relative_tolerance"])]
            measures[name] = {"value": value, "expected": expected, "ratio": value / expected,
                              "estimated_interval": [low, high], "permitted_interval": permitted,
                              "verdict": interval_verdict(low, high, *permitted),
                              "biological_bone_length": False}
        shift = [a - b for a, b in zip(geometry["target_points"]["Rshoulder"], points["sleeve_root"]["xy"])] if points["sleeve_root"]["xy"] is not None else None
        locations = {}
        for name, target in [("sleeve_root", "Rshoulder"), ("elbow", "Relbow"),
                             ("grip_axis_proxy", "grip_axis_proxy"), ("guard", "guard"), ("tip", "tip"), ("pommel", "pommel")]:
            if points[name]["xy"] is None:
                locations[name] = {"raw_error": None, "point_radius": None, "raw_interval_verdict": "UNKNOWN_UNOBSERVABLE",
                    "after_sleeve_translation_error": None, "used_for_fit": False, "independent": name != "grip_axis_proxy"}
                continue
            before = distance(points[name]["xy"], geometry["target_points"][target])
            moved = [v + delta for v, delta in zip(points[name]["xy"], shift)] if shift is not None else None
            after = distance(moved, geometry["target_points"][target]) if moved is not None else None
            locations[name] = {"raw_error": before, "point_radius": points[name]["radius"],
                               "raw_interval_verdict": interval_verdict(max(0, before - points[name]["radius"]), before + points[name]["radius"], 0, tol["position_tolerance_norm1024_px"]),
                               "after_sleeve_translation_error": after,
                               "used_for_fit": name == "sleeve_root",
                               "independent": name != "grip_axis_proxy"}
        # Center-point distance only; annotation uncertainty does not certify axis.
        g, p, t = points["guard"]["xy"], points["pommel"]["xy"], points["tip"]["xy"]
        axis_distance = abs((t[0] - p[0]) * (g[1] - p[1]) - (t[1] - p[1]) * (g[0] - p[0])) / distance(p, t) if all(v is not None for v in (g, p, t)) and distance(p, t) > 0 else None
        axis_review = observed.get("weapon_axis", {}).get("status", "UNKNOWN")
        unknown_length = any(item["verdict"].startswith("UNKNOWN") for item in measures.values())
        if unknown_length and observed["production_composite_allowed"]:
            raise ValueError("Unknown necessary length cannot support adoption")
        scale_failure = any(item["verdict"] == "FAIL" for item in measures.values())
        if scale_failure and observed["production_composite_allowed"]:
            raise ValueError("Review adoption conflicts with computed scale failure")
        report["groups"][group] = {"raw_sha256": sha(raw), "annotation_sha256": sha(path),
            "normalization_factor": factor, "canonical_origin": space["origin"], "pixel_center_inverse": True, "points": points, "lengths": measures,
            "locations": locations, "diagnostic_translation_only": shift,
            "translation_applied_to_source_pixels": False,
            "axis_center_distance": axis_distance,
            "axis_verdict": axis_review if axis_distance is not None else "UNKNOWN_UNOBSERVABLE",
            "axis_verdict_basis": "Actual image review, never hardcoded straight; center distance alone is not uncertainty-certified3px gate",
            "source_verdict": "FAIL_SOURCE_SCALE" if scale_failure else "REVIEW_NO_AUTO_PASS",
            "computed_scale_failure": scale_failure,
            "source_verdict_basis": "Any measured interval wholly outside predeclared tolerance; no automatic full-source PASS",
            "adoption_decision_from_review": observed["verdict"],
            "production_composite_allowed": observed["production_composite_allowed"],
            "production_decision_basis": path.relative_to(BASE).as_posix()}
    with (BASE / "checks/geometry-report.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({g: {k: round(v["value"], 2) if v["value"] is not None else None for k, v in row["lengths"].items()} for g, row in report["groups"].items()}))


if __name__ == "__main__":
    main()
