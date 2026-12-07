"""R023 one-time input preparation; no image generation or hold mutation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PREVIOUS = APP / "evidence/experiments/R022"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    for name in ("inputs", "contracts", "checks", "reviews", "attempts", "previews", "layers", "composites"):
        (BASE / name).mkdir(exist_ok=False)
    sources = [("01-complete-RIGHT-target1024.png", "01-A-isolated-target1024.png"),
               ("02-material-only.png", "02-material-only.png"),
               ("03-RIGHT-grip-anatomy-only.png", "03-RIGHT-grip-anatomy-only.png"),
               ("04-neutral-body-context1024.png", "04-neutral-body-context1024.png")]
    for before, after in sources:
        shutil.copyfile(PREVIOUS / "inputs" / before, BASE / "inputs" / after)
        assert sha(PREVIOUS / "inputs" / before) == sha(BASE / "inputs" / after)
    arm = np.array(Image.open(BASE / "inputs/01-A-isolated-target1024.png").convert("RGBA"))
    body = np.array(Image.open(BASE / "inputs/04-neutral-body-context1024.png").convert("RGBA"))
    assert arm.shape == body.shape == (1024, 1024, 4)
    protected = arm[:, :, 3] > 0
    added = (body[:, :, 3] > 0) & ~protected
    combined = arm.copy()
    combined[added] = body[added]
    Image.fromarray(combined).save(BASE / "inputs/01-C-target-with-body1024.png")
    Image.fromarray((added * 255).astype("uint8")).save(BASE / "inputs/C-added-context-mask.png")
    Image.fromarray((protected * 255).astype("uint8")).save(BASE / "inputs/RIGHT-protected-support-mask.png")
    changed = np.any(combined != arm, axis=2)
    assert np.array_equal(changed, added)
    assert np.array_equal(combined[protected], arm[protected])
    assert np.array_equal(combined[added], body[added])
    assert np.array_equal(combined[~added], arm[~added])
    # Diagnostic adjacency uses an explicitly defined8-neighbor,1pixel band.
    adjacent = added & binary_dilation(protected, structure=np.ones((3, 3), dtype=bool))
    roi = (410, 430, 480, 500)
    root_band = np.zeros(added.shape, dtype=bool)
    root_band[roi[1]:roi[3], roi[0]:roi[2]] = True
    save(BASE / "checks/input-pixel-report.json", {
        "id": "R023-PRIMARY-CONTEXT-PIXELS", "canvas": [1024, 1024],
        "protected_RIGHT_nonzero_alpha_pixels": int(protected.sum()), "added_context_pixels": int(added.sum()),
        "changed_RGBA_pixels": int(changed.sum()), "changed_protected_RGBA_pixels": 0,
        "new_pixels_not_from_same_coordinate_BODY": 0, "changed_outside_added_mask": 0,
        "adjacency": "8-neighbor Chebyshev1pixel band, excluding protected support",
        "added_adjacent_pixels": int(adjacent.sum()), "sleeve_root_ROI_xyxy": list(roi),
        "added_adjacent_in_root_ROI": int((adjacent & root_band).sum()),
        "added_adjacent_y_below370": int(adjacent[:370].sum()),
        "pixel_semantics": "C adds gray BODY only where original RIGHT alpha==0; original nonzero RIGHT RGBA all unchanged",
        "A_sha256": sha(BASE / "inputs/01-A-isolated-target1024.png"),
        "C_sha256": sha(BASE / "inputs/01-C-target-with-body1024.png")})
    board = Image.new("RGBA", (1050, 650), "#eef2ef")
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 21)
    for i, (label, pixels) in enumerate([("A：分開身體參考", arm), ("C：主目標也有灰身體", combined), ("差異：只新增灰人體", np.dstack([added * 35, added * 180, added * 160, added * 255]).astype("uint8"))]):
        bg = Image.new("RGBA", (1024, 1024), "#202934")
        bg.alpha_composite(Image.fromarray(pixels))
        board.alpha_composite(bg.resize((350, 350), Image.Resampling.NEAREST), (i * 350, 50))
        draw.text((i * 350 + 8, 10), label, font=font, fill="#203e43")
    draw.text((15, 430), "完整RIGHT原有5720個非零alpha像素逐點保留；只新增同座標灰身體。", font=font, fill="#203e43")
    draw.text((15, 468), "兩組仍各有相同圖四；C並非純排列變因，而是主目標額外加入上下文。", font=font, fill="#203e43")
    draw.text((15, 506), "本圖為實際輸入與新增mask，尚無模型回圖，不是成品。", font=font, fill="#203e43")
    board.save(BASE / "previews/input-A-C-and-added-mask.png")

    contract = read(PREVIOUS / "contracts/trial-v2.json")
    contract.update(id="R023-PRIMARY-CONTEXT-v1", method_used="0.19", recorded_at_utc=datetime.now(timezone.utc).isoformat(),
        purpose="Test additional same-coordinate neutral BODY context inside primary complete-RIGHT target while separate BODY reference remains constant",
        groups={"A": "New control call: same4 R022B reference bytes", "C": "New treatment call: only primary image1 gains gray BODY outside original RIGHT support"},
        changed_factor="Image1 additional primary gray BODY context; not pure spatial packing because separate reference4 remains",
        execution_order=["A", "C"], parent_trial="R022 (historical only, not a reused control output)")
    contract["fixed"] += ["reference2/3/4 original bytes and order", "original RIGHT nonzero RGBA in reference1", "source grouping completeRIGHTarm/hand/sword", "common prompt bytes for both new calls"]
    contract["transport"] = "Same existing GUI Luna writer via codex_tui; no known-conflicting CLI resume attempt or new session"
    contract["same_executor_history"] = "Same persistent Luna; no independent/blinded sessions. Repeated4thBODY info in C is part of intervention. Keep actual packets; never use A raw as C reference."
    contract["stop"] += ["extra head/torso/shoulder armor/second hand in source output", "sleeve root merged into gray context and cannot be located independently"]
    contract["geometry"]["actual_image_observations"] = "NOT_RUN"
    save(BASE / "contracts/trial-v1.json", contract)
    old = (PREVIOUS / "contracts/prompt-core-v2.txt").read_text(encoding="utf-8")
    core = old.replace("Reference1 is the fixed EDIT TARGET and controls viewpoint, pose, placement, scale and full component silhouette.",
        "Reference1 is the fixed EDIT TARGET: its colored complete RIGHT arm/hand/sword controls viewpoint, pose, placement, scale and full component silhouette. If neutral gray BODY context also appears in Reference1, it is only same-coordinate context for shoulder/body scale. Do not render, merge, or trace that gray body into the complete isolated RIGHT output; the independent sleeve attachment must remain identifiable. All original colored RIGHT pixels describe the same complete unoccluded part.")
    core = core.rstrip("\n")
    with (BASE / "contracts/prompt-core.txt").open("xb") as stream:
        stream.write(core.encode())
    for group in "AC":
        job = BASE / "attempts" / f"R023-SE-F03-RIGHT-{group}-A01"
        job.mkdir()
        files = [BASE / "inputs" / ("01-A-isolated-target1024.png" if group == "A" else "01-C-target-with-body1024.png")]
        files += [BASE / "inputs" / n for n in ("02-material-only.png", "03-RIGHT-grip-anatomy-only.png", "04-neutral-body-context1024.png")]
        roles = ["EDIT_TARGET_COMPLETE_RIGHT_WITH_OPTIONAL_GRAY_CONTEXT", "MATERIAL_ONLY", "RIGHT_GRIP_TOPOLOGY_NOT_CAMERA", "SEPARATE_NEUTRAL_BODY_CONTEXT"]
        refs = [{"order": i + 1, "role": role, "path": str(path), "sha256": sha(path)} for i, (role, path) in enumerate(zip(roles, files))]
        prompt = core + "\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n" + "\n".join(f"Image{ref['order']} [{ref['role']}]: {ref['path']}" for ref in refs)
        with (job / "prompt.txt").open("xb") as stream:
            stream.write(prompt.encode())
        save(job / "inputs.json", {"attempt_id": job.name, "group": group, "round": "R023", "action": "atk01", "direction": "SE", "frame": "F03",
            "role": "RIGHT_COMPLETE", "expected_canvas": [1024, 1024], "references": refs,
            "contract_path": "evidence/experiments/R023/contracts/trial-v1.json", "contract_sha256": sha(BASE / "contracts/trial-v1.json"),
            "common_prompt_sha256": sha(BASE / "contracts/prompt-core.txt"), "transparent_background": True, "backing_image_model": None})
        save(job / "tool-packet.json", {"prompt": prompt, "referenced_image_paths": [str(path) for path in files], "transparent_background": True})
    save(BASE / "inputs/source-receipt.json", {"id": "R023-SOURCES", "base_commit": "7770e4ec05f2732efce915dcb9ed7755fcdb23f4",
        "sources": [{"path": path.relative_to(APP).as_posix(), "sha256": sha(path)} for path in [
            APP / "METHOD.md", PREVIOUS / "contracts/trial-v2.json", PREVIOUS / "checks/measurement-policy.json",
            PREVIOUS / "outcome.json", APP / "evidence/publications/DEVLOG-20261127-R022/reviews/next-round-R023-input.md"]],
        "source_reference_files": [{"path": (PREVIOUS / "inputs" / before).relative_to(APP).as_posix(), "sha256": sha(PREVIOUS / "inputs" / before)} for before, _ in sources],
        "model": {"existing_session": "01a1ec7e-b958-7c41-a61c-63f19eba1669", "requested_role_model": "gpt-6-luna", "backing_image_model": None},
        "image_calls_so_far": 0, "owner_acceptance": "NOT_REVIEWED"})
    shutil.copyfile(PREVIOUS / "checks/measurement-policy.json", BASE / "inputs/measurement-policy-parent.json")
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    print(record_event(APP, {"event_id": "R023-S01-INPUTS-FROZEN", "round_id": "R023", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03",
        "stage": "design", "execution": "DONE", "verdict": "REVIEW", "operation": "Freeze a new control and primary-body-context treatment without changing original RIGHT pixels",
        "reason": "R022 preserved hand topology but failed component scale; test primary context before splitting more parts",
        "inputs": ["METHOD.md", "evidence/experiments/R022/outcome.json"],
        "outputs": ["evidence/experiments/R023/contracts/trial-v1.json", "evidence/experiments/R023/contracts/prompt-core.txt", "evidence/experiments/R023/checks/input-pixel-report.json", "evidence/experiments/R023/previews/input-A-C-and-added-mask.png"],
        "checks": [{"name": "RIGHT_pixel_identity", "verdict": "PASS", "value": int(protected.sum())}, {"name": "image_calls", "verdict": "NOT_RUN", "value": 0}]} )["status"])


if __name__ == "__main__":
    main()
