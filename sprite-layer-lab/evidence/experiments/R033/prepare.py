"""Pre-register fixed-registration rejection screening; never authorize art adoption."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    for name in ("inputs", "contracts", "reviews", "checks", "previews"):
        (BASE / name).mkdir(exist_ok=False)
    source = BASE.parent
    pairs = []
    for group in "AB":
        pairs += [(source / f"R031/attempts/R031-SE-F03-ARM_HAND-{group}-A01/raw.png", f"arm-{group}-raw.png"),
                  (source / f"R031/reviews/astra-{group}-observations.json", f"arm-{group}-prior-observations.json")]
    pairs += [(source / "R029/attempts/R029-SE-F03-WEAPON-B-A01/raw.png", "weapon-raw.png"),
              (source / "R029/reviews/astra-B-observations.json", "weapon-prior-observations.json"),
              (source / "R031/contracts/trial-v1.json", "arm-trial.snapshot.json"),
              (source / "R029/contracts/trial-v1.json", "weapon-trial.snapshot.json")]
    for number in [29, 31, 32]:
        pairs.append((source / f"R{number:03d}/checkpoints/C001/inventory.json", f"R{number:03d}-C001.snapshot.json"))
    pairs += [(APP / "METHOD.md", "METHOD-used.snapshot.md"), (APP / "runtime/generation-hold.json", "hold-before.json")]
    records = []
    for src, name in pairs:
        dst = BASE / "inputs" / name
        shutil.copyfile(src, dst)
        assert sha(src) == sha(dst)
        records.append({"source": src.relative_to(APP).as_posix(), "copy": dst.relative_to(APP).as_posix(), "sha256": sha(dst)})
    assert len(records) == 13
    contract = {
        "id": "R033-FIXED-REGISTRATION-CONTACT-REJECTION-v1", "status": "FROZEN_TRIAL", "lab": "layer", "method_used": "0.24",
        "action": "atk01", "direction": "SE", "frame": "F03", "primary_cases": 1,
        "question": "Can visible complete hand and hilt envelopes rule out contact under the original fixed inverse mapping, without promoting unknown source anatomy?",
        "hypothesis": "A conservative projected envelope separation may reject an impossible registered pair; intersecting bounds cannot confirm grip or solve layer occlusion.",
        "fixed_inputs": records,
        "pairs": {"A": {"arm": "arm-A-raw.png", "weapon": "weapon-raw.png"}, "B": {"arm": "arm-B-raw.png", "weapon": "weapon-raw.png"}},
        "design": "Two scheduled existing-source pairs, one shared weapon and one pose; descriptive, not new generation or independent A/B treatment trials.",
        "mapping": {"arm": {"origin": [384, 320], "side": 192}, "weapon": {"origin": [288, 128], "side": 352}},
        "native_canvas": [1254, 1254], "canonical_canvas": [1024, 1024],
        "coordinate_convention": "Continuous pixel-center indices. canonical=origin+(native+.5)*side/1254-.5. Box min/max are inclusive outer contour coordinates in native pixel-index units, not anatomical joints. Radii scale by side/1254.",
        "observation_protocol": {
            "source": "Existing Astra views three untouched native raw PNGs separately before newly computed pair overlays or distances; prior pose and targets already seen, not blind.",
            "feature_kind": "VISIBLE_COMPONENT_ENVELOPE",
            "hand": "Smallest conservative axis-aligned rectangle enclosing the entire visible grasping hand including thumb, all fingers and palm up to skin/cuff boundary. Not palm-center radius and not a grasp-axis estimate. If full projected grasping-hand envelope cannot be conservatively bounded because of cropping/uncertain missing contour, use null/UNKNOWN.",
            "hilt": "Conservative axis-aligned rectangle containing the entire grip between crossguard and pommel, including whole pommel and central guard junction. Guard wings may be included conservatively. Entire relevant visible component must fit; if not locatable use null/UNKNOWN.",
            "fields_each": ["box_native_xyxy_or_null", "boundary_uncertainty_native_px_or_null", "complete_visible_envelope_supported", "evidence", "limits"],
            "padding": "Astra supplies a nonnegative bound for boundary localization uncertainty from the actual native image; do not tune after mapped result. Add fixed .5native pixel for raster coverage to all four bounds. No tolerance from bone targets.",
            "lock": "Save and hash the actual region observations before calculating pair mapping, gap or rendering overlap. Do not replace or tune native bounds after reveal."
        },
        "decision": {
            "algorithm": "Map each native box with its source's original inverse, enlarge by (boundary_uncertainty+.5)*side/1254. Per-axis gap=max(a.min-b.max,b.min-a.max,0); Euclidean lower bound=sqrt(gapx^2+gapy^2).",
            "reject": "Only both independently supported conservative full envelopes and strictly positive post-padding separation permit REJECT_FIXED_REGISTRATION_CONTACT.",
            "otherwise": "UNKNOWN_NOT_EXCLUDED for intersecting/touching bounds; UNKNOWN_UNOBSERVABLE for null/unsupported bounds. Never emit contact PASS. Box overlap is necessary at most, not silhouette contact or topology evidence.",
            "scope": "Rejects only this source pair under these original fixed mappings and stated observation bounds. Does not reject either entire source for all placement or prove anatomy/rig-center correspondence."
        },
        "displays": {
            "complete_parts": "Preserve all three original RGBA files and fixed-mapped complete components. Uniform scale from original viewport only; no bbox-fit, post-return translation, rotation, mirror, warp, per-bone stretching or shortened sword.",
            "sampling": "Whole native RGBA resized with PIL NEAREST to predetermined viewport side192/352 then pasted at original integer origin on fresh transparent1024canvas. Exact pixel-center map matches the declared point inverse; no guide RGB pasted.",
            "orders": ["weapon_then_complete_arm", "complete_arm_then_weapon"],
            "meaning": "Both full-part alpha orders are diagnostic hypotheses, not accepted occlusion recipes. Retain all four pair/order overlays. No hand split, production mask, torso, shoulder armor, final sprite, animation or automatic winning-order selection."
        },
        "budgets": {"image_generation_calls": 0, "source_pairs": 2, "diagnostic_orders_per_pair": 2, "new_final_characters": 0, "new_animations": 0, "new_roles": 0},
        "hold": "Unchanged generation-hold bytes, no new allowance, no Luna or image generation call.",
        "legacy_flags": "All old diagnostic_assembly_allowed/production_composite_allowed flags and verdicts remain false/unchanged. This separate0.24reject-only contract permits diagnostic overlays only, not supported trial assembly.",
        "stop": ["No source hashes/mapping/bounds/padding tuning after observation lock", "Complete both fixed pairs and both display orders regardless of early appearance", "Unknown envelopes remain unknown and never guessed from targets", "No overlap-to-PASS or owner-acceptance promotion", "Existing Astra must review exact contract before source-region observation and final diagnostic review"],
        "owner_acceptance": "NOT_REVIEWED", "recorded_at_utc": datetime.now(timezone.utc).isoformat()
    }
    save(BASE / "contracts/trial-v1.json", contract)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=ROOT).decode().split()[0]
    assert head == remote == "c2afd4d4c14d7814f7af8dd7152dc747228f31d2"
    save(BASE / "inputs/source-receipt.json", {"id": "R033-SOURCES", "base_commit": head, "remote_main_equal": True, "inputs": records,
        "previous_phase": "R032 zero-generation calibration, method0.24 and reviewed L042 draft committed/pushed/readback.93standard tests,5output replay,42posts252PNG; goal incomplete, old source UNKNOWN unchanged.",
        "model_info": {"image_generation": "NOT_INVOKED", "historical_requested_role_model": "gpt-6-luna", "historical_backing_image_model": None, "reviewer": "existing Astra"}})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    record_event(APP, {"event_id": "R033-S01-CONTACT-CONTRACT", "round_id": "R033", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "design", "execution": "DONE", "verdict": "REVIEW",
        "operation": "固定兩組原座標手劍接觸排除診斷；四種疊序預覽均非人物成果", "reason": "先排除含誤差仍分離的搭配；重疊不代表握持正確，未知骨點不補填",
        "inputs": ["METHOD.md", "evidence/experiments/R032/outcome.json"], "outputs": ["evidence/experiments/R033/contracts/trial-v1.json", "evidence/experiments/R033/inputs/source-receipt.json"], "checks": [{"name": "generation_budget", "verdict": "NOT_RUN", "value": 0}]})
    data = build(APP)
    print(json.dumps({"status": "CONTRACT_FIXED_BEFORE_ANALYSIS", "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "image_calls": 0, "runs": len(data["runs"]), "warnings": len(data["warnings"])}))


if __name__ == "__main__":
    main()
