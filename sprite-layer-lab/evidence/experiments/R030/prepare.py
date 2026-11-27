"""Guide-only arm/hand framing pair; no image call and no returned-image fitting."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PARENT = BASE.parent / "R029"
ARM = BASE.parent / "R027"
MAPPING = {"A": {"origin": [0, 0], "side": 1024}, "B": {"origin": [384, 320], "side": 192}}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def request_point(point, mapping):
    return [(p + .5 - o) * 1024 / mapping["side"] - .5 for p, o in zip(point, mapping["origin"])]


def main():
    for name in ("inputs", "contracts", "checks", "reviews", "attempts", "previews"):
        (BASE / name).mkdir(exist_ok=False)
    source = ARM / "inputs/01-ARM_HAND-target1024.png"
    context = ARM / "inputs/04-neutral-body-context1024.png"
    arm, body = [Image.open(p).convert("RGBA") for p in (source, context)]
    count = lambda im: int(np.count_nonzero(np.asarray(im)[:, :, 3]))
    roi = (384, 320, 576, 512)
    assert count(arm) == count(arm.crop(roi)) == 3296
    candidates = [(384, 320, 576, 512), (368, 304, 592, 528), (352, 288, 608, 544)]
    save(BASE / "checks/guide-only-viewport-selection.json", {
        "status": "GUIDE_ONLY_PRECALL", "arm_bbox": list(arm.getbbox()), "selected": list(roi),
        "candidates": [{"roi": list(r), "arm_alpha": count(arm.crop(r)), "body_alpha": count(body.crop(r))} for r in candidates],
        "whole_arm_alpha": count(arm), "whole_body_alpha": count(body), "selected_body_alpha": count(body.crop(roi)),
        "body_retention_fraction": count(body.crop(roi)) / count(body), "body_complete_in_B": False,
        "selection_reason": "192 retains the complete arm/hand with margins and head/shoulder context; exploratory choice, not optimality evidence.",
        "new_raw_files_read": False, "coupled_changes": "Occupancy, resampling and less body context change together; not pure resolution or attention causality."})
    for src, name in [(source, "01-A-target1024.png"), (context, "04-A-body1024.png")]:
        shutil.copyfile(src, BASE / "inputs" / name)
    for im, prefix in [(arm, "01-B"), (body, "04-B")]:
        crop = im.crop(roi)
        crop.save(BASE / "inputs" / (prefix + "-native192.png"))
        crop.resize((1024, 1024), Image.Resampling.NEAREST).save(BASE / "inputs" / (prefix + ("-target1024.png" if prefix == "01-B" else "-body1024.png")))
    for name in ("02-material-only.png", "03-original-grip.png"):
        shutil.copyfile(ARM / "inputs" / name, BASE / "inputs" / name)
    shutil.copyfile(APP / "METHOD.md", BASE / "inputs/METHOD-used.snapshot.md")
    old = read(ARM / "contracts/trial-v1.json")
    geometry = copy.deepcopy(old["geometry"])
    geometry["native_conversion"] = "canonical=origin+(native+.5)*viewport_side/raw_side-.5; radius*=viewport_side/raw_side; fixed mapping only"
    geometry["actual_image_observations"] = "NOT_RUN_PRECALL"
    contract = {"id": "R030-ARM-HAND-VIEWPORT-v1", "status": "FROZEN_TRIAL", "method_used": "0.23", "action": "atk01", "direction": "SE", "frame": "F03",
        "hypothesis": "A fixed guide-only close viewport may improve continuous arm/hand projected scale and attachment placement without a new wrist seam.",
        "groups": {"A": "Fresh full1024 canvas ARM_HAND control", "B": "Fresh fixed192 viewport ARM_HAND; body context shares its crop"},
        "changed_factor": "Framing policy: refs1/4 crop and NEAREST resampling plus required prompt coordinate conversion; context becomes partial.",
        "fixed": ["R027 independently rendered complete mesh ids11/12/13", "canonical geometry/criteria", "refs2/3 bytes/path/order", "continuous upperarm/forearm/hand output", "existing Luna", "no prior raw reference"],
        "coordinate_mapping": MAPPING, "requested_canvas": [1024, 1024], "sampling": "NEAREST192to1024; no new guide detail, internal reference preprocessing UNKNOWN",
        "geometry": geometry, "criteria": old["criteria"],
        "observation_policy": old["measurement_policy"]["ARM_HAND"] + " Native annotated canvas must match untouched raw. Full hand topology remains independently reviewed; proxy13 is not finger truth.",
        "source_gates": old["source_gates"]["ARM_HAND"],
        "scope": "Complete continuous arm/hand sources only. No weapon, diagnostic assembly, masks, final character or animation in this two-call trial.",
        "budgets": {"total_image_calls": 2, "per_job": 1, "automatic_retry": 0}, "execution_order": ["A", "B"],
        "stop": ["One call/job, zero retry", "B requires unique A turn/call and full exact output_hint path with byte identity", "Wrong/missing/extra parts or scale/position failure stops source use", "Unknown hand or actual contact blocks assembly", "No post-return crop changes, bbox-fit, translation, scale, mirror, warp or finger stretching", "No 8direction expansion from this pair"],
        "history_limit": "Same persistent Luna has seen this pose; not blinded/independent. n1/group descriptive. R029 weapon success cannot certify arm/hand success.",
        "model_info": {"requested_role_model": "gpt-6-luna", "provider_returned_model": None, "backing_image_model": None},
        "owner_acceptance": "NOT_REVIEWED", "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json", contract)
    common = (ARM / "contracts/ARM_HAND-core.txt").read_text("utf-8")
    old_context = "Reference4 is same-coordinate neutral body context only; do not render it."
    assert common.count(old_context) == 1
    common = common.replace(old_context, "Reference4 is same-coordinate neutral body context only and may be truncated by the fixed viewport; do not render it or reconstruct its cropped-away areas.")
    old_sentence = "On the1024square the shoulder attachment is near(451.03,466.59), elbow bend(449.17,417.07), guide grip-axis proxy(480.17,358.61). The future shaft axis goes between projected guard(475.54,341.07) and pommel(485.72,379.65);"
    assert common.count(old_sentence) == 1
    (BASE / "contracts/common-core.txt").write_bytes(common.encode())
    converted = {}
    for group, mapping in MAPPING.items():
        points = {k: request_point(v, mapping) for k, v in geometry["target_points"].items() if k != "tip"}
        converted[group] = points
        pair = lambda k: "(" + ",".join(f"{v:.2f}" for v in points[k]) + ")"
        sentence = "On the1024square the shoulder attachment is near" + pair("Rshoulder") + ", elbow bend" + pair("Relbow") + ", guide grip-axis proxy" + pair("grip_axis_proxy") + ". The future shaft axis goes between projected guard" + pair("guard") + " and pommel" + pair("pommel") + ";"
        core = common.replace(old_sentence, sentence)
        (BASE / "contracts" / (group + "-core.txt")).write_bytes(core.encode())
        job = BASE / "attempts" / f"R030-SE-F03-ARM_HAND-{group}-A01"
        job.mkdir()
        names = [f"01-{group}-target1024.png", "02-material-only.png", "03-original-grip.png", f"04-{group}-body1024.png"]
        roles = ["COMPLETE_ARM_HAND_EDIT_TARGET", "MATERIAL_ONLY", "RIGHT_HAND_TOPOLOGY_ONLY_NOT_POSE_OR_WEAPON", "SAME_VIEWPORT_PARTIAL_BODY_CONTEXT"]
        refs = [{"order": i+1, "role": roles[i], "path": str(BASE / "inputs" / name), "sha256": sha(BASE / "inputs" / name)} for i, name in enumerate(names)]
        prompt = core + "\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n" + "\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        (job / "prompt.txt").write_bytes(prompt.encode())
        save(job / "inputs.json", {"attempt_id": job.name, "round": "R030", "group": group, "role": "ARM_HAND", "expected_canvas": [1024, 1024], "references": refs, "coordinate_mapping": mapping,
            "contract_path": "evidence/experiments/R030/contracts/trial-v1.json", "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "transparent_background": True, "backing_image_model": None})
        save(job / "tool-packet.json", {"prompt": prompt, "referenced_image_paths": [r["path"] for r in refs], "transparent_background": True})
    save(BASE / "checks/prompt-coordinate-conversion.json", {"status": "PRECALL_FIXED", "canonical_targets": geometry["target_points"], "request_targets": converted, "mapping": MAPPING, "precision_decimals": 2, "raw_fit": False})
    records = []
    for name in ("dispatch.py", "capture_call.py", "verify_exact_artifact.py", "prepare_transport.py", "close_hold.py", "activate_trial.py", "analyze_sources.py"):
        src = PARENT / name
        code = src.read_text("utf-8").replace("R029", "R030").replace("R030-SE-F03-WEAPON", "R030-SE-F03-ARM_HAND")
        if name == "dispatch.py":
            code = code.replace('if key=="B":mapped("A","continue-B.json")', 'if key=="B":\n        mapped("A","continue-B.json")\n        exact=read(BASE/"checks/A-full-artifact-path.json")\n        if exact["status"]!="EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED" or exact["raw_sha256"]!=sha(BASE/"attempts"/JOBS["A"]/"raw.png"):raise ValueError("Full A artifact path is not verified")')
        if name in ("activate_trial.py", "close_hold.py"):
            code = code.replace("R028-SE-F03-WEAPON-B-A01", "R029-SE-F03-WEAPON-B-A01")
        if name == "activate_trial.py":
            code = code.replace("r028_actual_guard", "r030_actual_guard").replace("81standard tests", "standard unit tests")
        if name == "analyze_sources.py":
            code = code.replace("guide-and-source-viewports.png", "guide-and-arm-viewports.png")
        (BASE / name).write_bytes(code.encode())
        records.append({"source": src.relative_to(APP).as_posix(), "source_sha256": sha(src), "destination": name, "sha256": sha(BASE / name), "change": "Round/job IDs; prior completed anchor R029; B additionally requires exact full-path receipt" if name == "dispatch.py" else "Round/job IDs, prior hold anchor, labels only; no image editing"})
    shutil.copyfile(PARENT / "measurement_core.py", BASE / "measurement_core.py")
    records.append({"source": "evidence/experiments/R029/measurement_core.py", "source_sha256": sha(PARENT / "measurement_core.py"), "destination": "measurement_core.py", "sha256": sha(BASE / "measurement_core.py"), "change": "BYTE_IDENTICAL; same nullable ARM_HAND rules"})
    save(BASE / "checks/code-lineage.json", {"files": records, "image_calls": 0})
    subprocess.run([sys.executable, str(BASE / "prepare_transport.py")], check=True)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 18)
    board = Image.new("RGBA", (1120, 1120), "#eef2ef")
    draw = ImageDraw.Draw(board)
    for row, prefix in enumerate(("01", "04")):
        for col, group in enumerate("AB"):
            name = f"{prefix}-{group}-" + ("target1024.png" if prefix == "01" else "body1024.png")
            im = Image.open(BASE / "inputs" / name).convert("RGBA")
            bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
            board.alpha_composite(bg.resize((512, 512), Image.Resampling.NEAREST), (col*560+20, row*560+40))
            draw.text((col*560+20, row*560+10), group + (" arm/hand guide, not AI art" if prefix == "01" else " gray context; B partial"), font=font, fill="#203e43")
    board.save(BASE / "previews/actual-guide-viewports.png")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP.parent).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=APP.parent).decode().split()[0]
    assert head == remote == "99dbfbc24293a8e473b5b0cf50b20dd1cab1e191"
    sources = [APP / "METHOD.md", BASE / "inputs/METHOD-used.snapshot.md", ARM / "outcome.json", ARM / "contracts/trial-v1.json", ARM / "checks/guide-render-report.json", source, context,
        PARENT / "outcome.json", PARENT / "checkpoints/C001/inventory.json", APP / "evidence/experiments/R016/feedback.json"]
    save(BASE / "inputs/source-receipt.json", {"id": "R030-SOURCES", "base_commit": head, "remote_main_equal": True, "method_used": "0.23", "method_snapshot_before_calls": True,
        "source_files": [{"path": p.relative_to(APP).as_posix(), "sha256": sha(p)} for p in sources], "image_calls": 0, "previous_phase": "R029+L040 committed, pushed and actual remote content read back; goal incomplete"})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    record_event(APP, {"event_id": "R030-S01-VIEWPORT-DESIGN", "round_id": "R030", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "design", "execution": "DONE", "verdict": "REVIEW",
        "operation": "固定完整連續臂手的全畫布與192近景對照", "reason": "武器代理尺寸已有單例支持，完整臂手比例仍失敗；先驗來源再處理接合",
        "inputs": ["METHOD.md", "evidence/experiments/R027/outcome.json", "evidence/experiments/R029/outcome.json"], "outputs": ["evidence/experiments/R030/contracts/trial-v1.json", "evidence/experiments/R030/checks/guide-only-viewport-selection.json"],
        "checks": [{"name": "image_calls", "verdict": "NOT_RUN", "value": 0}]})
    print(json.dumps({"status": "PREPARED_NO_CALL", "roi": roi, "whole_arm_alpha": count(arm), "retained_body": count(body.crop(roi))}))


if __name__ == "__main__":
    main()
