"""R024 grip-reference presentation scale, no generation or source-art repair."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PARENT = APP / "evidence/experiments/R023"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    for name in ("inputs", "contracts", "checks", "reviews", "attempts", "previews", "layers", "composites"):
        (BASE / name).mkdir(exist_ok=False)
    originals = [("01-A-isolated-target1024.png", "01-RIGHT-target1024.png"),
                 ("02-material-only.png", "02-material-only.png"),
                 ("03-RIGHT-grip-anatomy-only.png", "03-A-original-grip.png"),
                 ("04-neutral-body-context1024.png", "04-neutral-body-context1024.png")]
    for before, after in originals:
        shutil.copyfile(PARENT / "inputs" / before, BASE / "inputs" / after)
        assert sha(PARENT / "inputs" / before) == sha(BASE / "inputs" / after)
    grip = Image.open(BASE / "inputs/03-A-original-grip.png").convert("RGBA")
    assert grip.size == (460, 600)
    small = grip.resize((230, 300), Image.Resampling.LANCZOS)
    reduced = Image.new("RGBA", grip.size, (0, 0, 0, 0))
    reduced.paste(small, (115, 150))
    reduced.save(BASE / "inputs/03-D-half-size-grip.png")
    a = np.array(grip)
    d = np.array(reduced)
    placement = np.zeros((600, 460), dtype=bool)
    placement[150:450, 115:345] = True
    assert np.array_equal(d[150:450, 115:345], np.array(small))
    assert np.all(d[~placement] == 0)
    Image.fromarray((placement * 255).astype("uint8")).save(BASE / "inputs/D-placement-rectangle-mask.png")
    save(BASE / "checks/reference-presentation.json", {"id": "R024-REF3-PRESENTATION", "source_canvas": [460, 600],
        "A_artwork_scale": 1, "D_artwork_scale": 0.5, "D_raster_size": [230, 300], "D_paste_xy": [115, 150],
        "same_canvas": True, "same_transparent_background": True, "fixed_canvas_center": [230, 300],
        "resampling": "Pillow LANCZOS RGBA", "crop_or_rotation_or_mirror": False,
        "whole_original_reference_extent_used": True, "D_outside_placement_nonzero_RGBA": 0,
        "A_nonzero_alpha_pixels": int((a[:, :, 3] > 0).sum()), "D_nonzero_alpha_pixels": int((d[:, :, 3] > 0).sum()),
        "A_sha256": sha(BASE / "inputs/03-A-original-grip.png"), "D_sha256": sha(BASE / "inputs/03-D-half-size-grip.png"),
        "limits": "Size presentation also changes effective finger detail and antialiasing; not pure attention causality or new anatomy truth. No failed generated raw was resized."})
    board = Image.new("RGBA", (1000, 740), "#eef2ef")
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 22)
    for i, (label, image) in enumerate([("A：參考原尺寸／460×600", grip), ("D：整張0.5倍／畫布相同", reduced)]):
        bg = Image.new("RGBA", image.size, "#202934")
        bg.alpha_composite(image)
        board.alpha_composite(bg, (i * 500 + 20, 55))
        draw.text((i * 500 + 20, 15), label, font=font, fill="#203e43")
    draw.text((20, 675), "真實圖3輸入；沒有裁手／柄或更換掌形。角色目標與其餘參考不變。", font=font, fill="#203e43")
    board.save(BASE / "previews/ref3-A-D-same-canvas.png")
    parent = read(PARENT / "contracts/trial-v2.json")
    contract = {"id": "R024-REF3-SCALE-v1", "status": "FROZEN_TRIAL", "method_used": "0.19",
        "action": "atk01", "direction": "SE", "frame": "F03",
        "purpose": "Compare original versus half-size full grip reference foreground on the same transparent canvas",
        "groups": {"A": "Fresh control, original full image3 at1x", "D": "Fresh treatment, same full image3 at0.5x centered on original canvas"},
        "changed_factor": "Reference3 foreground presentation size and its unavoidable effective-raster-detail change only",
        "fixed": ["primary RIGHT guide bytes and source geometry", "reference2/4 bytes and all reference order",
                  "common prompt core", "ref3 canvas/background/center/content identity", "completeRIGHTarm/hand/sword output grouping",
                  "camera/phase/native1024request", "unchanged raw before observation", "same existing Luna", "one call per new group"],
        "budgets": {"image_calls_per_group": 1, "total_image_calls": 2, "automatic_retries": 0}, "execution_order": ["A", "D"],
        "same_executor_history": "Same persistent Luna; not blinded or independent. R023A is historical only, new control A required.",
        "geometry": parent["geometry"], "measurement_policy": parent["measurement_policy"], "raw_evaluation": parent["raw_evaluation"],
        "registration": parent["registration"], "compositing": parent["compositing"], "criteria": parent["criteria"], "stop": parent["stop"],
        "reporting_priority": "Blade/hilt ratio diagnostic, absolute projected lengths and RIGHT observable support; no geometry-only adoption if hand becomes UNKNOWN",
        "ratio_policy": "Preplanned diagnostic, shared endpoints not independent evidence; original individual length/location/axis gates remain authoritative",
        "transport": "Existing GUI writer via reviewed exact packet loader, no CLI/new role/API fallback",
        "reference_preparation": "checks/reference-presentation.json", "parent_geometry_contract": {"path": "evidence/experiments/R023/contracts/trial-v2.json", "sha256": sha(PARENT / "contracts/trial-v2.json")},
        "owner_acceptance": "NOT_REVIEWED", "backing_image_model": None, "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json", contract)
    shutil.copyfile(PARENT / "contracts/prompt-core.txt", BASE / "contracts/prompt-core.txt")
    core = (BASE / "contracts/prompt-core.txt").read_text(encoding="utf-8")
    roles = ["EDIT_TARGET_COMPLETE_RIGHT_WITH_OPTIONAL_GRAY_CONTEXT", "MATERIAL_ONLY", "RIGHT_GRIP_TOPOLOGY_NOT_CAMERA", "SEPARATE_NEUTRAL_BODY_CONTEXT"]
    for group in "AD":
        job = BASE / "attempts" / f"R024-SE-F03-RIGHT-{group}-A01"
        job.mkdir()
        names = ["01-RIGHT-target1024.png", "02-material-only.png", "03-A-original-grip.png" if group == "A" else "03-D-half-size-grip.png", "04-neutral-body-context1024.png"]
        refs = [{"order": i + 1, "role": role, "path": str(BASE / "inputs" / name), "sha256": sha(BASE / "inputs" / name)} for i, (role, name) in enumerate(zip(roles, names))]
        prompt = core + "\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n" + "\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        with (job / "prompt.txt").open("xb") as stream:
            stream.write(prompt.encode())
        save(job / "inputs.json", {"attempt_id": job.name, "group": group, "round": "R024", "action": "atk01", "direction": "SE", "frame": "F03",
            "role": "RIGHT_COMPLETE", "expected_canvas": [1024, 1024], "references": refs, "contract_path": "evidence/experiments/R024/contracts/trial-v1.json",
            "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "common_prompt_sha256": sha(BASE / "contracts/prompt-core.txt"), "transparent_background": True, "backing_image_model": None})
        save(job / "tool-packet.json", {"prompt": prompt, "referenced_image_paths": [x["path"] for x in refs], "transparent_background": True})
    save(BASE / "inputs/source-receipt.json", {"id": "R024-SOURCES", "base_commit_at_stage_start": "7770e4ec05f2732efce915dcb9ed7755fcdb23f4",
        "parent_worktree_trial": "R023; source version pinned by hashes, pending combined-stage commit",
        "sources": [{"path": path.relative_to(APP).as_posix(), "sha256": sha(path)} for path in [APP / "METHOD.md", PARENT / "contracts/trial-v2.json", PARENT / "outcome.json", PARENT / "checks/weapon-ratio-diagnostic.json"]],
        "reference_sources": [{"path": (PARENT / "inputs" / before).relative_to(APP).as_posix(), "sha256": sha(PARENT / "inputs" / before)} for before, _ in originals],
        "existing_session": "01a1ec7e-b958-7c41-a61c-63f19eba1669", "requested_model": "gpt-6-luna", "backing_image_model": None, "image_calls_so_far": 0})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    print(record_event(APP, {"event_id": "R024-S01-REFERENCE-PRESENTATION", "round_id": "R024", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03",
        "stage": "design", "execution": "DONE", "verdict": "REVIEW", "operation": "Freeze full versus half-size grip-reference presentation on identical canvas",
        "reason": "R023 complete rigid weapon ratios remain wrong; isolate reference3 presentation before changing pose or grouping",
        "inputs": ["evidence/experiments/R023/outcome.json", "evidence/experiments/R023/checks/weapon-ratio-diagnostic.json"],
        "outputs": ["evidence/experiments/R024/contracts/trial-v1.json", "evidence/experiments/R024/checks/reference-presentation.json", "evidence/experiments/R024/previews/ref3-A-D-same-canvas.png"],
        "checks": [{"name": "new_image_calls", "verdict": "NOT_RUN", "value": 0}]} )["status"])


if __name__ == "__main__":
    main()
