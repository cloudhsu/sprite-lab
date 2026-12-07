"""Conservative projected-envelope exclusion, deliberately without a contact PASS."""
from pathlib import Path
import hashlib
import json
import math

from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def expanded_box(observation, mapping, native_side=1254):
    """Map a visible outer envelope and inflate; never turn a point into a box."""
    if not observation.get("complete_visible_envelope_supported") or observation.get("box_native_xyxy") is None:
        return None
    assert observation.get("feature_kind") == "VISIBLE_COMPONENT_ENVELOPE"
    box = observation["box_native_xyxy"]
    radius = observation.get("boundary_uncertainty_native_px")
    if len(box) != 4 or radius is None or not all(math.isfinite(v) for v in [*box, radius]):
        raise ValueError("Finite native bounds and declared boundary uncertainty required")
    if radius < 0 or not (0 <= box[0] <= box[2] < native_side and 0 <= box[1] <= box[3] < native_side):
        raise ValueError("Native envelope outside canvas or invalid uncertainty")
    side = mapping["side"]
    if not math.isfinite(side) or side <= 0 or native_side <= 0:
        raise ValueError("Invalid fixed mapping")
    origin = mapping["origin"]
    converted = [origin[i % 2] + (value+.5)*side/native_side-.5 for i, value in enumerate(box)]
    padding = (radius+.5)*side/native_side
    return {"unexpanded_xyxy": converted, "padding_canonical_px": padding,
            "expanded_xyxy": [converted[0]-padding, converted[1]-padding, converted[2]+padding, converted[3]+padding]}


def screen(hand, hilt, arm_mapping, weapon_mapping, numerical_epsilon=1e-8):
    arm = expanded_box(hand, arm_mapping)
    weapon = expanded_box(hilt, weapon_mapping)
    common = {"hand": arm, "hilt": weapon, "contact_pass": False, "adoption_allowed": False,
              "actual_grasp_axis": "UNKNOWN_UNOBSERVABLE", "finger_palm_depth": "UNKNOWN_NOT_ESTABLISHED",
              "numerical_epsilon_canonical_px": numerical_epsilon}
    if arm is None or weapon is None:
        return {**common, "verdict": "UNKNOWN_UNOBSERVABLE", "gap_lower_bound_canonical_px": None}
    a, b = arm["expanded_xyxy"], weapon["expanded_xyxy"]
    dx = max(a[0]-b[2], b[0]-a[2], 0.)
    dy = max(a[1]-b[3], b[1]-a[3], 0.)
    distance = math.hypot(dx, dy)
    return {**common, "per_axis_separation_canonical_px": [dx, dy], "gap_lower_bound_canonical_px": distance,
            "verdict": "REJECT_FIXED_REGISTRATION_CONTACT" if distance > numerical_epsilon else "UNKNOWN_NOT_EXCLUDED"}


def main():
    contract_path = BASE / "contracts/trial-v2.json"
    contract = read(contract_path)
    approval = read(BASE / "reviews/astra-protocol-review.json")
    assert approval["approved"] is True and approval["contract_sha256"] == sha(contract_path)
    observations_path = BASE / "reviews/astra-region-observations.json"
    observations = read(observations_path)
    lock = read(BASE / "checks/observation-lock.json")
    assert lock["observations_sha256"] == sha(observations_path)
    assert lock["contract_sha256"] == sha(contract_path)
    for row in contract["fixed_inputs"]:
        assert sha(BASE.parents[2] / row["copy"]) == row["sha256"]
    for key, filename in [("arm-A", "arm-A-raw.png"), ("arm-B", "arm-B-raw.png"), ("weapon", "weapon-raw.png")]:
        assert observations["regions"][key]["raw_sha256"] == sha(BASE / "inputs" / filename)
        assert observations["regions"][key]["canvas"] == contract["native_canvas"]
    components = {}
    for key in ["arm-A", "arm-B", "weapon"]:
        im = Image.open(BASE / "inputs" / (key+"-raw.png")).convert("RGBA")
        assert list(im.size) == contract["native_canvas"]
        mapping = contract["mapping"]["weapon" if key == "weapon" else "arm"]
        component = Image.new("RGBA", tuple(contract["canonical_canvas"]), (0, 0, 0, 0))
        component.alpha_composite(im.resize((mapping["side"], mapping["side"]), Image.Resampling.NEAREST), tuple(mapping["origin"]))
        path = BASE / "previews" / (key+"-fixed-canonical.png")
        assert not path.exists()
        component.save(path)
        components[key] = component
    report = {"id": "R033-CONTACT-EXCLUSION", "contract_sha256": sha(contract_path), "observation_lock_sha256": sha(BASE / "checks/observation-lock.json"),
        "image_calls": 0, "new_model_sources": 0, "new_final_characters": 0, "new_animations": 0, "cases": {},
        "scope": "Necessary projected envelope exclusion only; overlapping bounds do not establish silhouette contact, grasp axis, occlusion, handedness or anatomy.",
        "legacy_verdicts_changed": False, "legacy_assembly_flags_changed": False, "owner_acceptance": "NOT_REVIEWED"}
    for group in "AB":
        result = screen(observations["regions"]["arm-"+group], observations["regions"]["weapon"], contract["mapping"]["arm"], contract["mapping"]["weapon"])
        arm = components["arm-"+group]
        weapon = components["weapon"]
        for order, bottom, top in [("weapon_then_complete_arm", weapon, arm), ("complete_arm_then_weapon", arm, weapon)]:
            output = Image.alpha_composite(bottom, top)
            path = BASE / "previews" / f"{group}-{order}.png"
            assert not path.exists()
            output.save(path)
        # Bound outlines are a display only. Formal production masks stay out of scope.
        background = Image.new("RGBA", tuple(contract["canonical_canvas"]), "#007f7f")
        background.alpha_composite(weapon)
        background.alpha_composite(arm)
        draw = ImageDraw.Draw(background)
        for key, color in [("hand", "#ffbd40"), ("hilt", "#55e5ff")]:
            if result[key] is not None:
                draw.rectangle(tuple(result[key]["expanded_xyxy"]), outline=color, width=1)
        background.save(BASE / "previews" / f"{group}-expanded-envelopes.png")
        report["cases"][group] = result
    report["counts"] = {"fixed_source_pairs": 2, "registered_diagnostic_orders": 4,
        "rejected_fixed_pairs": sum(v["verdict"] == "REJECT_FIXED_REGISTRATION_CONTACT" for v in report["cases"].values()),
        "unknown_pairs": sum(v["verdict"].startswith("UNKNOWN") for v in report["cases"].values()), "contact_pass_pairs": 0}
    with (BASE / "checks/contact-report.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"status": "SCREEN_RECORDED_NO_CONTACT_PASS", **report["counts"]}))


if __name__ == "__main__":
    main()
