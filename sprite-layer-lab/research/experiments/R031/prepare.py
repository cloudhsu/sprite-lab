"""Two prospectively fixed repeats of R030-B, not a new framing comparison."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PARENT = BASE.parent / "R030"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    for folder in ("inputs", "contracts", "checks", "reviews", "attempts", "previews"):
        (BASE / folder).mkdir(exist_ok=False)
    copies = [("01-B-target1024.png", "01-target1024.png"), ("02-material-only.png", "02-material-only.png"), ("03-original-grip.png", "03-original-grip.png"),
        ("04-B-body1024.png", "04-body1024.png"), ("01-A-target1024.png", "01-canonical-arm1024.png")]
    records = []
    for old, new in copies:
        source, target = PARENT / "inputs" / old, BASE / "inputs" / new
        shutil.copyfile(source, target); assert sha(source) == sha(target)
        records.append({"source": source.relative_to(APP).as_posix(), "destination": target.relative_to(APP).as_posix(), "sha256": sha(target)})
    shutil.copyfile(APP / "METHOD.md", BASE / "inputs/METHOD-used.snapshot.md")
    old = read(PARENT / "contracts/trial-v1.json")
    mapping = {g: {"origin": [384, 320], "side": 192} for g in "AB"}
    contract = {"id": "R031-FIXED-ARM-HAND-REPEATS-v1", "status": "FROZEN_TRIAL", "method_used": "0.23", "action": "atk01", "direction": "SE", "frame": "F03",
        "question": "Does the unchanged R030-B fixed192 production policy yield supported complete arm/hand sources across two additional candidates?",
        "groups": {"A": "Fixed192 repeat1", "B": "Fixed192 repeat2, literal same prompt and four references as A"},
        "design": "Fixed-count descriptive repeat series, no new fullcanvas control, no treatment contrast, no random assignment or independence claim",
        "fixed": ["R030-B task core bytes", "same four reference bytes/order and common current paths", "same192 viewport and1024 request", "canonical geometry/criteria", "continuous full arm/hand", "same Luna role", "no prior generated raw reference"],
        "changed_factor": "Only new executions scheduled; no authored prompt/reference/viewport changes. Internal causes of observed differences are unexposed; job destinations and sequence identity remain outside actual image packet",
        "coordinate_mapping": mapping, "requested_canvas": [1024, 1024], "geometry": old["geometry"], "criteria": old["criteria"],
        "observation_policy": old["observation_policy"], "source_gates": old["source_gates"], "scope": old["scope"],
        "budgets": {"total_image_calls": 2, "per_job": 1, "automatic_retry": 0}, "execution_order": ["A", "B"],
        "candidate_selection": "Complete both scheduled calls before source selection; no early stop on a good candidate and no adaptive extra calls. Retain all failed/unknown candidates. Necessary technical support selects follow-up source candidates only, no assembly or owner acceptance.",
        "historical_context": "R030-B belongs to the same fixed policy but is historical; report new2 and historical-plus-new3 separately, not as three independent cases or a new controlled A/B trial.",
        "stop": ["Each scheduled job once, no retries; both completed unless transport/role/hash/tool failure", "B waits for unique A turn/call, full exact output_hint path and original/raw byte identity", "Unknown exact call mapping means inspect same turn, never resend", "No prompt, viewport, tolerance, point semantic or radius tuning after output", "No bbox-fit, mirror, warp, translation or limb shortening", "Wrong/unknown hand or unresolved necessary geometry prevents source use; all masks/assembly/final characters out of scope"],
        "history_limit": "Persistent Luna and reviewer have seen this pose; not blind or independent. Same latent model/seed controls unavailable. n2 is descriptive variability only.",
        "model_info": {"requested_role_model": "gpt-6-luna", "provider_returned_model": None, "backing_image_model": None}, "owner_acceptance": "NOT_REVIEWED", "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json", contract)
    core = (PARENT / "contracts/B-core.txt").read_bytes()
    (BASE / "contracts/common-core.txt").write_bytes(core)
    for group in "AB":
        (BASE / "contracts" / (group + "-core.txt")).write_bytes(core)
        job = BASE / "attempts" / f"R031-SE-F03-ARM_HAND-{group}-A01"; job.mkdir()
        names = ["01-target1024.png", "02-material-only.png", "03-original-grip.png", "04-body1024.png"]
        roles = ["COMPLETE_ARM_HAND_EDIT_TARGET", "MATERIAL_ONLY", "RIGHT_HAND_TOPOLOGY_ONLY_NOT_POSE_OR_WEAPON", "SAME_VIEWPORT_PARTIAL_BODY_CONTEXT"]
        refs = [{"order": i+1, "role": roles[i], "path": str(BASE / "inputs" / name), "sha256": sha(BASE / "inputs" / name)} for i, name in enumerate(names)]
        prompt = core.decode() + "\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n" + "\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        (job / "prompt.txt").write_bytes(prompt.encode())
        save(job / "inputs.json", {"attempt_id": job.name, "round": "R031", "group": group, "role": "ARM_HAND", "expected_canvas": [1024, 1024], "references": refs,
            "contract_path": "evidence/experiments/R031/contracts/trial-v1.json", "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "coordinate_mapping": mapping[group], "transparent_background": True, "backing_image_model": None})
        save(job / "tool-packet.json", {"prompt": prompt, "referenced_image_paths": [r["path"] for r in refs], "transparent_background": True})
    a, b = [BASE / "attempts" / f"R031-SE-F03-ARM_HAND-{g}-A01" for g in "AB"]
    assert (a / "prompt.txt").read_bytes() == (b / "prompt.txt").read_bytes()
    assert (a / "tool-packet.json").read_bytes() == (b / "tool-packet.json").read_bytes()
    save(BASE / "checks/fixed-policy-identity.json", {"status": "PRECALL_LITERAL_IDENTICAL", "two_packet_sha256": sha(a / "tool-packet.json"), "core_equal_R030_B": sha(BASE / "contracts/common-core.txt") == sha(PARENT / "contracts/B-core.txt"), "reference_copies": records,
        "mapping": mapping, "new_crop_or_resampling": False, "new_calls_planned": 2, "historical_fixed192_sources": 1, "independent_fixed_cases": 1, "new_image_calls": 0})
    lineage = []
    names = ["dispatch.py", "capture_call.py", "verify_exact_artifact.py", "prepare_transport.py", "activate_trial.py", "close_hold.py", "measure_arms.py", "analyze_sources.py", "presentation.py", "verify_replay.py", "verify_viewer.mjs"]
    for name in names:
        source = PARENT / name; code = source.read_text("utf-8").replace("R030", "R031")
        if name in ("activate_trial.py", "close_hold.py"):
            code = code.replace("R029-SE-F03-WEAPON-B-A01", "R030-SE-F03-ARM_HAND-B-A01")
        if name == "analyze_sources.py":
            code = code.replace('inputs/01-A-target1024.png', 'inputs/01-canonical-arm1024.png')
        if name == "presentation.py":
            code = code.replace('f"01-{group}-target1024.png"', '"01-target1024.png"').replace('f"04-{group}-body1024.png"', '"04-body1024.png"')
            code = code.replace('固定視窗來源，非人物合成', '固定條件重複來源，非人物合成')
            code = code.replace('(" · 全畫布連續臂手" if group == "A" else " · 固定192連續臂手")', '(" · 固定192候選1" if group == "A" else " · 固定192候選2")')
            code = code.replace('A／B 實際底圖與部分灰上下文', '兩次共同底圖與部分灰上下文')
        if name == "verify_replay.py":
            code = code.replace('f"inputs/01-{g}-target1024.png"', '"inputs/01-canonical-arm1024.png"')
        (BASE / name).write_bytes(code.encode())
        lineage.append({"source": source.relative_to(APP).as_posix(), "source_sha256": sha(source), "destination": name, "sha256": sha(BASE / name), "change": "Round/job IDs, latest hold anchor; shared target/body paths and fixed-repeat labels; unchanged measurement/nullable/scope gates"})
    shutil.copyfile(PARENT / "measurement_core.py", BASE / "measurement_core.py")
    lineage.append({"source": "evidence/experiments/R030/measurement_core.py", "source_sha256": sha(PARENT / "measurement_core.py"), "destination": "measurement_core.py", "sha256": sha(BASE / "measurement_core.py"), "change": "BYTE_IDENTICAL to previously tested frozen core"})
    save(BASE / "checks/code-lineage.json", {"files": lineage, "new_image_calls": 0})
    subprocess.run([sys.executable, str(BASE / "prepare_transport.py")], check=True)
    board = Image.new("RGBA", (1120, 620), "#eef2ef"); draw = ImageDraw.Draw(board)
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 18)
    for i, name in enumerate(["01-target1024.png", "04-body1024.png"]):
        im = Image.open(BASE / "inputs" / name).convert("RGBA"); bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
        board.alpha_composite(bg.resize((512, 512), Image.Resampling.NEAREST), (i*560+20, 45))
        draw.text((i*560+20, 12), ["Same full arm/hand guide for both calls", "Same partial gray context for both calls"][i], font=font, fill="#203e43")
    draw.text((20, 580), "Both calls use identical prompt and four refs. Not a new fullcanvas/close-view comparison.", font=font, fill="#203e43")
    board.save(BASE / "previews/actual-guide-viewports.png")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP.parent).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=APP.parent).decode().split()[0]
    assert head == remote == "1cc9e20e819c6386b74ac4ef604e3b87c20ca2d6"
    paths = [APP / "METHOD.md", BASE / "inputs/METHOD-used.snapshot.md", PARENT / "outcome.json", PARENT / "checkpoints/C001/inventory.json", PARENT / "contracts/trial-v1.json", APP / "evidence/experiments/R016/feedback.json"]
    save(BASE / "inputs/source-receipt.json", {"id": "R031-SOURCES", "base_commit": head, "remote_main_equal": True, "method_snapshot_before_calls": True,
        "previous_goal_turn_classification": "PROGRESS: actual R0302calls, measured AFAIL/BUNKNOWN, source/reader/replay reviewed,145file checkpoint and L0416cards committed/pushed/readback. Full goal incomplete.",
        "source_files": [{"path": p.relative_to(APP).as_posix(), "sha256": sha(p)} for p in paths], "new_image_calls": 0, "configured_role": "gpt-6-luna", "backing_image_model": None})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    record_event(APP, {"event_id": "R031-S01-FIXED-REPEATS", "round_id": "R031", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "design", "execution": "DONE", "verdict": "REVIEW",
        "operation": "固定192近景、同提示詞與參考圖，預定兩次新候選", "reason": "上一輪位置改善但長度區間仍未知；先驗固定條件變異，不改圖層或量測門檻",
        "inputs": ["METHOD.md", "evidence/experiments/R030/outcome.json"], "outputs": ["evidence/experiments/R031/contracts/trial-v1.json", "evidence/experiments/R031/checks/fixed-policy-identity.json"], "checks": [{"name": "new_image_calls", "verdict": "NOT_RUN", "value": 0}]})
    print(json.dumps({"status": "PREPARED_NO_CALL", "literal_identical_packets": True, "planned_calls": 2, "actual_calls": 0}))


if __name__ == "__main__":
    main()
