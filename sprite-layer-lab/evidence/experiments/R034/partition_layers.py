"""Project-scoped visible-core occlusion diagnostic; never infer hidden anatomy."""
from pathlib import Path
import hashlib
import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def split_rgba(image, mask):
    image = image.convert("RGBA")
    values = np.asarray(mask)
    if values.shape != (image.height, image.width) or not np.isin(values, [0, 255]).all():
        raise ValueError("Same native canvas and binary mask required")
    selected = values == 255
    back = np.array(image); front = np.zeros_like(back)
    front[selected] = back[selected]
    back[selected, 3] = 0
    return Image.fromarray(back), Image.fromarray(front)


def polygon_mask(size, polygons):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for polygon in polygons:
        if len(polygon) < 3 or not all(len(p) == 2 and all(math.isfinite(v) for v in p) and 0 <= p[0] < size[0] and 0 <= p[1] < size[1] for p in polygon):
            raise ValueError("Native polygon outside declared image")
        draw.polygon([tuple(p) for p in polygon], fill=255)
    return mask


def mapped(image, mapping):
    side = mapping["side"]; x, y = mapping["origin"]
    if not (isinstance(side, int) and side > 0 and x >= 0 and y >= 0 and x+side <= 1024 and y+side <= 1024):
        raise ValueError("Original mapping must fit canonical canvas")
    output = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    output.alpha_composite(image.convert("RGBA").resize((side, side), Image.Resampling.NEAREST), (x, y))
    return output


def changed_pixels(a, b):
    return np.any(np.asarray(a) != np.asarray(b), axis=2)


def visible_changed_pixels(a, b):
    a = np.asarray(a); b = np.asarray(b)
    return (a[:, :, 3] != b[:, :, 3]) | (((a[:, :, 3] > 0) | (b[:, :, 3] > 0)) & np.any(a[:, :, :3] != b[:, :, :3], axis=2))


def control_outputs(reference, observed_core, line_mask):
    """Known overlap intentionally distinguishes valid order from insensitive reassembly."""
    original = np.array(reference.convert("RGBA"))
    core = (np.asarray(observed_core) == 255) & (original[:, :, 3] == 255)
    mask = Image.fromarray((core*255).astype("uint8"))
    back, front = split_rgba(reference, mask)
    support_pixels = core & (np.asarray(line_mask) == 255)
    support = np.zeros_like(original)
    support[support_pixels] = [255, 0, 255, 255]  # Explicit diagnostic material, not reconstructed hilt.
    support = Image.fromarray(support)
    correct = Image.alpha_composite(Image.alpha_composite(back, support), front)
    mutant = Image.alpha_composite(Image.alpha_composite(back, front), support)
    empty1 = Image.alpha_composite(back, front)
    empty2 = Image.alpha_composite(front, back)
    predicted = support_pixels & np.any(original != np.asarray(support), axis=2)
    actual = changed_pixels(mutant, reference)
    report = {"actual_overlap_pixels": int(support_pixels.sum()), "predicted_mutant_difference_pixels": int(predicted.sum()),
        "actual_mutant_difference_pixels": int(actual.sum()), "correct_RGBA_equal": np.array_equal(np.asarray(correct), original),
        "mutant_difference_support_equal_prediction": np.array_equal(actual, predicted),
        "empty_order_equal": not visible_changed_pixels(empty1, empty2).any(),
        "empty_raw_RGBA_equal": np.array_equal(np.asarray(empty1), np.asarray(empty2)),
        "empty_order_comparison": "Alpha and visibleRGB; zero-alpha latentRGB cannot establish visible order sensitivity",
        "empty_overlap_verdict": "INSENSITIVE_NO_OVERLAP",
        "positive_control_verdict": "PASS_COMPOSITOR_ONLY" if support_pixels.any() and predicted.any() and np.array_equal(np.asarray(correct), original) and np.array_equal(actual, predicted) else "FAIL_OR_INSENSITIVE"}
    return report, {"correct": correct, "wrong-order": mutant, "empty-overlap": empty1,
                    "known-support": support, "front-core": front, "back": back, "opaque-core-mask": mask}


def png(path, image):
    if path.exists():
        raise FileExistsError(path)
    image.save(path)


def main():
    contract_path = BASE / "contracts/trial-v1.json"
    contract = read(contract_path)
    review = read(BASE / "reviews/astra-protocol-review.json")
    lock = read(BASE / "checks/observation-lock.json")
    observation_path = BASE / "reviews/astra-visible-core-observations.json"
    observation = read(observation_path)
    assert review["approved"] is True and review["contract_sha256"] == sha(contract_path)
    assert lock["observations_sha256"] == sha(observation_path) and lock["contract_sha256"] == sha(contract_path)
    for row in contract["fixed_inputs"]:
        assert sha(APP / row["copy"]) == row["sha256"]
    reference = Image.open(BASE / "inputs/reference-grip.png").convert("RGBA")
    ref = observation["reference"]
    assert ref["canvas"] == list(reference.size) and ref["raw_sha256"] == sha(BASE / "inputs/reference-grip.png")
    assert ref["visible_finger_core_supported"] and ref["polygons_native"]
    refmask = polygon_mask(reference.size, ref["polygons_native"])
    line = Image.new("L", reference.size, 0)
    ImageDraw.Draw(line).line([tuple(ref["upper_exposed_hilt_xy"]), tuple(ref["lower_exposed_hilt_xy"])], fill=255, width=13)
    controls, outputs = control_outputs(reference, refmask, line)
    for point in [ref["upper_exposed_hilt_xy"], ref["lower_exposed_hilt_xy"]]:
        xy = tuple(point)
        assert outputs["correct"].getpixel(xy) == reference.getpixel(xy)
        assert outputs["wrong-order"].getpixel(xy) == reference.getpixel(xy)
    for name, image in outputs.items():
        png(BASE / ("masks" if name.endswith("mask") else "previews") / ("reference-"+name+".png"), image)
    assert controls["positive_control_verdict"] == "PASS_COMPOSITOR_ONLY" and controls["empty_order_equal"], controls
    arm = Image.open(BASE / "inputs/arm-raw.png").convert("RGBA")
    weapon_raw = Image.open(BASE / "inputs/weapon-raw.png").convert("RGBA")
    mappings = contract["contrast"]["mapping"]
    arm_map = mapped(arm, mappings["arm"]); weapon_map = mapped(weapon_raw, mappings["weapon"])
    assert np.array_equal(np.asarray(arm_map), np.asarray(Image.open(BASE / "inputs/arm-canonical.png")))
    assert np.array_equal(np.asarray(weapon_map), np.asarray(Image.open(BASE / "inputs/weapon-canonical.png")))
    whole_hand_front = Image.alpha_composite(weapon_map, arm_map)
    whole_weapon_front = Image.alpha_composite(arm_map, weapon_map)
    assert np.array_equal(np.asarray(whole_hand_front), np.asarray(Image.open(BASE / "inputs/baseline-hand-front.png")))
    assert np.array_equal(np.asarray(whole_weapon_front), np.asarray(Image.open(BASE / "inputs/baseline-weapon-front.png")))
    target = observation["target"]
    assert target["canvas"] == list(arm.size) and target["raw_sha256"] == sha(BASE / "inputs/arm-raw.png")
    report = {"id": "R034-VISIBLE-CORE-LAYER-CONTRAST", "contract_sha256": sha(contract_path), "observation_lock_sha256": sha(BASE / "checks/observation-lock.json"),
        "reference_control": controls, "target": {}, "image_calls": 0, "new_model_sources": 0, "new_final_characters": 0, "new_animations": 0,
        "legacy_verdicts_and_flags_changed": False, "actual_grasp_axis": "UNKNOWN", "full_rear_palm_depth": "UNKNOWN", "owner_acceptance": "NOT_REVIEWED"}
    if not target["visible_finger_core_supported"] or target["polygons_native"] is None:
        report["target_status"] = "NOT_RUN_UNOBSERVABLE_CORE"
    else:
        nominal = polygon_mask(arm.size, target["polygons_native"])
        radius = target["boundary_uncertainty_native_px"]
        if not isinstance(radius, int) or radius < 0 or radius > 31:
            raise ValueError("Declared native integer uncertainty radius0..31 required")
        masks = {"inner": nominal.filter(ImageFilter.MinFilter(2*radius+1)) if radius else nominal,
                 "nominal": nominal, "outer": nominal.filter(ImageFilter.MaxFilter(2*radius+1)) if radius else nominal}
        overlap = (np.asarray(arm_map)[:, :, 3] > 0) & (np.asarray(weapon_map)[:, :, 3] > 0)
        for name, mask in masks.items():
            back, front = split_rgba(arm, mask)
            back_map = mapped(back, mappings["arm"]); front_map = mapped(front, mappings["arm"])
            reassembled = Image.alpha_composite(back_map, front_map)
            assert np.array_equal(np.asarray(reassembled), np.asarray(arm_map))
            output = Image.alpha_composite(Image.alpha_composite(back_map, weapon_map), front_map)
            vs_hand = changed_pixels(output, whole_hand_front); vs_weapon = changed_pixels(output, whole_weapon_front)
            assert not (vs_hand & ~overlap).any() and not (vs_weapon & ~overlap).any()
            png(BASE / "masks" / (name+"-front-core-native.png"), mask)
            png(BASE / "layers" / (name+"-back-native.png"), back)
            png(BASE / "layers" / (name+"-front-native.png"), front)
            png(BASE / "layers" / (name+"-back-canonical.png"), back_map)
            png(BASE / "layers" / (name+"-front-canonical.png"), front_map)
            png(BASE / "previews" / (name+"-three-layer-diagnostic.png"), output)
            report["target"][name] = {"selected_native_mask_pixels": int(np.count_nonzero(np.asarray(mask))),
                "actual_part_overlap_pixels": int(overlap.sum()), "different_pixels_vs_whole_hand_front": int(vs_hand.sum()),
                "different_pixels_vs_whole_weapon_front": int(vs_weapon.sum()), "differences_outside_actual_overlap": 0,
                "back_front_reassembly_equal": True, "visible_evidence": "NO_NEW_VISIBLE_EVIDENCE" if not vs_hand.any() else "CHANGED_VISIBILITY_ONLY_REQUIRES_REVIEW",
                "production_allowed": False}
        inner = Image.open(BASE / "previews/inner-three-layer-diagnostic.png")
        outer = Image.open(BASE / "previews/outer-three-layer-diagnostic.png")
        report["target_uncertainty_changed_pixels"] = int(changed_pixels(inner, outer).sum())
        report["target_status"] = "DIAGNOSTIC_ONLY_UNKNOWN_DEPTH"
    with (BASE / "checks/occlusion-report.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2); stream.write("\n")
    print(json.dumps({"status": "OCCLUSION_CONTROL_AND_CONTRAST_RECORDED", "reference_overlap": controls["actual_overlap_pixels"], "mutant_changed": controls["actual_mutant_difference_pixels"],
        "target_status": report["target_status"], "target": report["target"], "image_calls": 0}))


if __name__ == "__main__":
    main()
