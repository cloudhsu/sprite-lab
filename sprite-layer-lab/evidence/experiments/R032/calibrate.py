"""Exact scaffold controls and image-proxy observability; never regrade old art."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8"))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def boundary512(points, camera, renderer):
    values = np.asarray(points, dtype=float)
    projected = renderer.camera_project(values, camera["views"]["SE"], camera["pitch_degrees"])
    return projected[:, :2] * camera["scale_px_per_unit"] + np.asarray(camera["origin"])


def center_index1024(boundary):
    return np.asarray(boundary, dtype=float) * 2 - .5


def to_request(point, mapping, requested=1024):
    return [(p + .5 - o) * requested / mapping["side"] - .5 for p, o in zip(point, mapping["origin"])]


def to_canonical(point, mapping, native=1024):
    return [o + (p + .5) * mapping["side"] / native - .5 for p, o in zip(point, mapping["origin"])]


def recover_color_center(image, color):
    data = np.asarray(image.convert("RGBA"))
    y, x = np.where(np.all(data[:, :, :3] == np.asarray(color), axis=2) & (data[:, :, 3] == 255))
    if not len(x):
        raise ValueError("Designed marker not found")
    return [float(x.mean()), float(y.mean())], int(len(x))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    contract = read(BASE / "contracts/trial-v1.json")
    observations_path = BASE / "reviews/astra-unmarked-observations.json"
    observations = read(observations_path); lock = read(BASE / "checks/observation-lock.json")
    assert lock["observation_sha256"] == sha(observations_path)
    assert lock["new_marker_or_projection_outputs_created_before_lock"] is False
    assert observations["protocol_status"] == "APPROVED_FOR_ZERO_IMAGE_CALL_CALIBRATION"
    assert observations["contract_sha256"] == sha(BASE / "contracts/trial-v1.json")
    app = BASE.parents[2]
    for row in contract["fixed_inputs"]:
        assert sha(app / row["copy"]) == row["sha256"], row["copy"]
    renderer = module(BASE / "inputs/pose3d_renderer.py", "r032_frozen_renderer")
    core = module(BASE / "inputs/legacy-measurement-core.snapshot.py", "r032_legacy_core")
    camera = read(BASE / "inputs/camera.json")
    meshes = read(BASE / "inputs/F03-mesh.json")["parts"]
    rig = next(x for x in read(BASE / "inputs/rig-v5.json")["frames"] if x["frame"] == "F03")
    cylinder = [x for x in meshes if x["id"] == 11 and len(x["vertices"]) == 22]
    assert len(cylinder) == 1
    cylinder = cylinder[0]; vertices = np.asarray(cylinder["vertices"], dtype=float)
    joint_names = ["Rshoulder", "Relbow"]
    joints = np.asarray([rig["joints"][n] for n in joint_names], dtype=float)
    center_error = np.linalg.norm(vertices[-2:] - joints, axis=1)
    assert bool(np.all(center_error <= contract["criteria"]["world_center_identity_epsilon"]))
    p_boundary = boundary512(joints, camera, renderer)
    p_index = center_index1024(p_boundary)
    ring_reports = []
    for i in range(2):
        ring = vertices[i*10:(i+1)*10]
        points = center_index1024(boundary512(ring, camera, renderer))
        ring_center_error = float(np.linalg.norm(points.mean(axis=0) - p_index[i]))
        assert ring_center_error <= contract["criteria"]["projected_ring_center_epsilon"]
        maximum_y = float(points[:, 1].max())
        extreme = points[np.isclose(points[:, 1], maximum_y, atol=1e-10, rtol=0)].mean(axis=0)
        ring_reports.append({"joint": joint_names[i], "center_index1024": p_index[i].tolist(), "projected_ring_mean_error": ring_center_error,
            "lower_projected_ring_extreme": extreme.tolist(), "lower_extreme_offset_from_center": (extreme - p_index[i]).tolist(),
            "lower_extreme_is_not_joint_center": True, "surface_visibility_not_inferred_from_projection": True})
    parts = [m for m in meshes if m["id"] in (11, 12, 13)]
    project = lambda points: renderer.camera_project(points, camera["views"]["SE"], camera["pitch_degrees"])
    rendered, depth, ids = renderer.render_triangles(parts, project, camera["cell"][0], camera["scale_px_per_unit"], camera["origin"])
    expected = Image.open(BASE / "inputs/unmarked-canonical1024.png").convert("RGBA")
    rendered1024 = Image.fromarray(rendered).resize((1024, 1024), Image.Resampling.NEAREST)
    assert np.array_equal(np.asarray(rendered1024), np.asarray(expected)), "Frozen guide must replay exactly"
    cap_faces = [f for f in cylinder["faces"] if 20 in f]
    assert len(cap_faces) == 10
    cap_mesh = {**cylinder, "faces": cap_faces}
    cap_image, cap_depth, _ = renderer.render_triangles([cap_mesh], project, camera["cell"][0], camera["scale_px_per_unit"], camera["origin"])
    cap_present = cap_image[:, :, 3] > 0
    cap_visible = cap_present & (cap_depth >= depth - 1e-8)
    px, py = np.floor(p_boundary[0]).astype(int)
    cap_visibility = {"projected_cap_samples512": int(cap_present.sum()), "visible_or_equal_depth_cap_samples512": int(cap_visible.sum()),
        "occluded_cap_samples512": int((cap_present & ~cap_visible).sum()), "nearest_center_sample512_xy": [int(px), int(py)],
        "nearest_center_sample_visible_cap": bool(cap_visible[py, px]), "nearest_sample_is_not_exact_point_visibility_certificate": True,
        "basis": "Separate actual shoulder-cap triangles versus full arm/hand z-buffer; no mean-depth shortcut or anatomy claim"}
    diagnostic = rendered.copy()
    diagnostic[cap_present & ~cap_visible] = [220, 40, 180, 255]
    diagnostic[cap_visible] = [32, 240, 140, 255]
    cap_display = Image.fromarray(diagnostic).resize((1024, 1024), Image.Resampling.NEAREST)
    cap_display = cap_display.crop((384, 320, 576, 512)).resize((1024, 1024), Image.Resampling.NEAREST)
    assert not (BASE / "previews/cap-surface-visibility.png").exists()
    cap_display.save(BASE / "previews/cap-surface-visibility.png")
    old = {"geometry": contract["legacy_geometry"], "criteria": contract["legacy_criteria"]}
    mapping = contract["guide_mapping"]
    base_observed = {"canvas": observations["native_canvas"], "observed_points": observations["observed_points"],
        "handedness": {"status": "NOT_APPLICABLE_GUIDE_CALIBRATION"}, "diagnostic_assembly_allowed": False, "production_composite_allowed": False,
        "verdict": "UNMARKED_GUIDE_OBSERVABILITY_ONLY"}
    with Image.open(BASE / "inputs/unmarked-near192-to1024.png") as im:
        assert list(im.size) == base_observed["canvas"]
    unmarked = core.analyze_job("ARM_HAND", base_observed, old, mapping)
    exact = {**base_observed, "observed_points": {name: {"xy": to_request(point, mapping), "uncertainty_radius_px": 0} for name, point in zip(["sleeve_root", "elbow"], p_index)}, "verdict": "DESIGNED_MARKER_COORDINATE_CONTROL_NOT_ART"}
    exact_control = core.analyze_job("ARM_HAND", exact, old, mapping)
    assert exact_control["scale_verdict"] == "PASS_PROXY_LENGTHS_ONLY"
    assert all(p["verdict"] == "PASS_PROXY_INTERVAL_ONLY" for p in exact_control["locations"].values())
    marker_image = Image.open(BASE / "inputs/unmarked-near192-to1024.png").convert("RGBA")
    draw = ImageDraw.Draw(marker_image); font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 18)
    draw.text((14, 14), "Designed 3D-center markers / diagnostic only; NOT visible anatomy truth", font=font, fill="white")
    colors = {"sleeve_root": (255, 32, 32), "elbow": (32, 255, 64)}
    recovered = {**base_observed, "observed_points": {}, "verdict": "SECONDARY_RENDERED_MARKER_RECOVERY_NOT_ART"}
    marker_details = {}
    for name, point in exact["observed_points"].items():
        x, y = [round(v) for v in point["xy"]]
        draw.ellipse((x-4, y-4, x+4, y+4), fill=(*colors[name], 255))
        draw.text((x+12, y-12), {"sleeve_root": "projected shoulder center", "elbow": "projected elbow center"}[name], font=font, fill="white")
    marker_path = BASE / "previews/marked-control.png"; assert not marker_path.exists(); marker_image.save(marker_path)
    with Image.open(marker_path) as saved:
        decoded_marker = saved.convert("RGBA")
    assert np.array_equal(np.asarray(decoded_marker), np.asarray(marker_image)), "PNG must preserve designed marker pixels"
    for name, color in colors.items():
        center, count = recover_color_center(decoded_marker, color)
        recovered["observed_points"][name] = {"xy": center, "uncertainty_radius_px": math.sqrt(.5)}
        marker_details[name] = {"color": list(color), "pixels": count, "recovered_native_center": center, "rounding_radius_native": math.sqrt(.5)}
    recovered_control = core.analyze_job("ARM_HAND", recovered, old, mapping)
    assert recovered_control["scale_verdict"] == "PASS_PROXY_LENGTHS_ONLY"
    assert all(p["verdict"] == "PASS_PROXY_INTERVAL_ONLY" for p in recovered_control["locations"].values())
    optional = {}
    for name, point in observations["optional_distinct_points"].items():
        optional[name] = {"xy": None if point["xy"] is None else to_canonical(point["xy"], mapping),
            "radius": None if point["uncertainty_radius_px"] is None else point["uncertainty_radius_px"] * mapping["side"] / 1024,
            "semantic": name, "substituted_for_primary": False}
    a, b = [optional[n]["xy"] for n in ("lower_rim_visible", "elbow_transition_visible")]
    optional_pair = {"distance": None if a is None or b is None else math.dist(a, b), "old_length_gate_applied": False,
        "reason": "Distinct visible rim/material-transition endpoints are not certified homologues of shoulder/elbow centers; no ratio/grading against bone proxy"}
    convention = {}
    for i, name in enumerate(joint_names):
        target = np.asarray(old["geometry"]["target_points"][name])
        convention[name] = {"boundary512": p_boundary[i].tolist(), "boundary1024": (p_boundary[i]*2).tolist(), "center_index1024": p_index[i].tolist(), "legacy_target": target.tolist(),
            "legacy_minus_boundary1024": (target-p_boundary[i]*2).tolist(), "legacy_minus_center_index1024": (target-p_index[i]).tolist(),
            "legacy_matches_boundary_within_rounding": bool(np.all(np.abs(target-p_boundary[i]*2) <= contract["criteria"]["legacy_rounding_coordinate_epsilon"]))}
    report = {"id": "R032-CALIBRATION-v1", "image_generation_calls": 0, "new_model_sources": 0, "new_final_characters": 0, "new_animations": 0,
        "driver_sha256": sha(Path(__file__)), "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "unmarked_observation_sha256": sha(observations_path), "observation_lock_sha256": sha(BASE / "checks/observation-lock.json"),
        "known_geometry": {"id11_cylinder_cap_centers_equal_rig_joints": True, "world_center_errors": center_error.tolist(), "rings": ring_reports, "full_guide_replay_pixel_equal": True, "cap_visibility": cap_visibility},
        "coordinate_convention": convention, "unmarked_guide": unmarked, "exact_designed_marker_control": exact_control,
        "rendered_marker_recovery_secondary": {"scope": "Secondary saved-PNG recovery diagnostic, not a new primary result or anatomy observation", "source_png_sha256": sha(marker_path), "decoded_PNG_pixels_equal_in_memory_design": True, "markers": marker_details, "result": recovered_control},
        "optional_distinct_visible_features": optional, "optional_visible_feature_pair": optional_pair,
        "interpretation_limits": ["Unmarked primary points remainnull; no numerical R031 annotation bias can be inferred", "Marker PASS validates known-coordinate mapping/arithmetic only; guide has no finger/cloth anatomy truth", "Ring edge/surface and joint center are distinct features; do not swap meanings to pass", "Half-pixel convention must be reported separately; constant offset does not explain segment-length excess", "All R030/R031 results and adoption0 retained, no retrospective promotion"]}
    save(BASE / "checks/calibration-report.json", report)
    print(json.dumps({"status": "CALIBRATED_REFERENCE_ONLY", "unmarked_scale": unmarked["scale_verdict"], "primary_points_observable": sum(p["xy"] is not None for p in observations["observed_points"].values()),
        "exact_marker_scale": exact_control["scale_verdict"], "recovered_marker_scale": recovered_control["scale_verdict"], "visible_cap_samples": cap_visibility["visible_or_equal_depth_cap_samples512"], "optional_distinct_feature_distance": optional_pair["distance"], "new_image_calls": 0}))


if __name__ == "__main__":
    main()
