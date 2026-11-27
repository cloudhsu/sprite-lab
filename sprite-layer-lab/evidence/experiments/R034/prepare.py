"""Pre-register a sensitive occlusion control and one fixed-source layer contrast."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    for name in ["inputs", "contracts", "reviews", "checks", "masks", "layers", "previews"]:
        (BASE / name).mkdir(exist_ok=False)
    prior = BASE.parent / "R033"
    pairs = [(BASE.parent / "R031/inputs/03-original-grip.png", "reference-grip.png"),
        (prior / "inputs/arm-A-raw.png", "arm-raw.png"), (prior / "inputs/weapon-raw.png", "weapon-raw.png"),
        (prior / "previews/arm-A-fixed-canonical.png", "arm-canonical.png"),
        (prior / "previews/weapon-fixed-canonical.png", "weapon-canonical.png"),
        (prior / "previews/A-weapon_then_complete_arm.png", "baseline-hand-front.png"),
        (prior / "previews/A-complete_arm_then_weapon.png", "baseline-weapon-front.png"),
        (prior / "contracts/trial-v2.json", "prior-contract.snapshot.json"),
        (prior / "checkpoints/C001/inventory.json", "R033-C001.snapshot.json"),
        (APP / "METHOD.md", "METHOD-used.snapshot.md"),
        (APP / "ART_BRIEF.md", "ART_BRIEF-used.snapshot.md"),
        (APP / "runtime/generation-hold.json", "hold-before.json")]
    rows = []
    for src, name in pairs:
        dst = BASE / "inputs" / name
        shutil.copyfile(src, dst); assert sha(src) == sha(dst)
        rows.append({"source": src.relative_to(APP).as_posix(), "copy": dst.relative_to(APP).as_posix(), "sha256": sha(dst)})
    contract = {"id": "R034-VISIBLE-FOREGROUND-OCCLUSION-v1", "status": "FROZEN_TRIAL", "method_used": "0.24",
        "lab": "layer", "action": "atk01", "direction": "SE", "frame": "F03",
        "question": "Does a visible-finger partition add evidence beyond whole-hand sorting, and can the compositor demonstrably hide/reveal a genuinely overlapping known hilt control?",
        "fixed_inputs": rows, "source_selection": "R031-A fixed before region annotation; no picking between A/B after masks. Same R029-B complete weapon and original R033 inverses.",
        "reference_scope": "R002-A04-derived reference is general visible grip topology only. Wrist enters opposite screen side and hilt axis differs; NOT a same-camera/handedness/target-pixel authority for SE/F03. No transfer of its coordinates to target.",
        "controls": {
            "reference_observation": "Existing Astra independently marks one or more clearly visible front finger interior polygons, plus upper and lower exposed hilt points, in untouched reference460x600. Mark any unobservable edgeUNKNOWN, never draw missing palm.",
            "synthetic_support": "A deliberately known narrow strip between observed upper/lower hilt centers, radius6reference pixels. Intersect it ONLY with opaque(alpha255) observed foreground-core pixels. It is a diagnostic hidden continuation, not recovered original hilt or anatomy.",
            "positive": "Split reference pixels into complement and observed foreground core. Place synthetic hidden support between them; correct order must reproduce original RGBA byte-for-byte, preserve original visible upper/lower hilt probes and have positive actual overlap.",
            "mutant": "Place that same support after the foreground; require nonzero visible differences confined exactly to the predicted support-vs-original unequal pixels. Saved mutant is intentional control error, not failed image generation.",
            "empty_overlap": "With no hidden continuation, front/back reassembly is equal in either order. Mark INSENSITIVE_NO_OVERLAP, never claim it validates occlusion.",
            "stop": "If reference points or foreground core cannot be independently marked, or known overlap has no opaque pixels, stop control and do not execute target partition."
        },
        "target_observation": {
            "raw": "inputs/arm-raw.png at1254x1254, independently from reference coordinates and before new partition images",
            "kind": "VISIBLE_FINGER_FOREGROUND_CORE, not full anatomical segmentation or bone/grasp center",
            "fields": ["polygons_native_or_null", "boundary_uncertainty_native_px_or_null", "visible_finger_core_supported", "unknown_interfaces", "evidence"],
            "semantic": "Only clearly visible flexed-finger and thumb-terminal interiors asserted to remain in front of the hilt hypothesis. If boundaries are unclear retain explicitUNKNOWN; remaining hand is a rear-layer stress hypothesis, not observed rear palm.",
            "ordering": "Get existing Astra contract approval and both raw annotations; save/hash observations before masks or controlled outputs. Prior views/pose known, not blind."
        },
        "contrast": {
            "baselines": ["original complete weapon then complete arm/hand", "original complete arm/hand then complete weapon"],
            "intervention": "Split the SAME fixed arm raster into complementary back and visible-finger-front masks; render back arm→SAME complete weapon→front finger core",
            "uncertainty": "Nominal polygon plus inner/outer masks from erosion/dilation by declared native boundary radius. These are boundary sensitivity scenarios, not independently generated candidates or three accepted masks. Preserve all.",
            "mapping": {"arm": {"origin": [384, 320], "side": 192}, "weapon": {"origin": [288, 128], "side": 352}},
            "sampling": "Original1254native masks and original RGBA use the same NEAREST to192/352 and original integer origins on transparent1024canvas; source shape and weapon length unchanged",
            "partial_depth": "Where target has no observable finger/palm boundary recordUNKNOWN; diagnostics cannot infer complete rear palm or actual grip from a closed fist."
        },
        "criteria": {
            "mechanical": ["reference correctRGBAexact with realoverlap", "mutant visible-difference support matches prediction", "empty-overlap explicitly insensitive",
                "front/back component reassembly equals untouched mapped complete arm", "original baseline pair PNG identity", "target differences confined to actual mapped arm/weapon alpha-overlap", "complete weapon bytes/coordinates unchanged"],
            "visual": ["Read visible flexed-finger contours independently", "Inspect upper/lower exposed hilt and guard/pommel continuity", "Record new internal seams or arbitrary mask cuts", "Compare to whole-hand-front without assuming more layers helps"],
            "no_improvement": "If nominal equals whole-hand-front, recordNO_NEW_VISIBLE_EVIDENCE; if it alters unknown interfaces without independent depth evidence, retainUNKNOWN or reject partition. Numerical reconstruction cannot establish art correctness.",
            "selection": "No automatic winning production recipe, formal source adoption or owner acceptance."
        },
        "budget": {"image_generation_calls": 0, "source_cases": 1, "existing_arm_sources": 1, "existing_weapon_sources": 1,
                   "reference_control_case": 1, "target_boundary_scenarios": 3, "new_final_characters": 0, "new_animations": 0, "new_roles": 0},
        "hold": "Keep runtime/generation-hold.json byte-identical; no allowances, no Luna/image_gen calls",
        "permissions": "Separately reviewed diagnostic-only foreground masks under METHOD0.24 research scope. Old source diagnostic_assembly_allowed/production_composite_allowed remainfalse; no torso, production mask or final sprite.",
        "stop": ["No source fitting/translation/rotation/mirror/warping or weapon shortening", "No changing polygons/radii after outcome reveal", "All scheduled scenarios retained even if worse", "Unknown source proportion/anatomy/contact remainUNKNOWN", "If independent source annotation fails, complete the useful reference control only and document targetNOT_RUN"],
        "owner_acceptance": "NOT_REVIEWED", "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json", contract)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP.parent).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=APP.parent).decode().split()[0]
    assert head == remote == "3a33fc2d68f20649345d0e54a59189f7da15365e"
    save(BASE / "inputs/source-receipt.json", {"base_commit": head, "remote_main_equal": True, "inputs": rows,
        "previous_turn": "PROGRESS: R032 calibration and reviewed L042 published locally asdraft, then R033 two fixed pairs/four orders measuredUNKNOWN, 89frozen files,100tests/10exactreplay, sharedviewer, committed/pushed/readback. Full goal remains incomplete.",
        "current_model": "NOT_INVOKED", "historical_backing_image_model": None, "roles": "Existing Astra reused; Luna not invoked",
        "tool_gap": "Existing R033 uses whole-part alpha_composite, R027 combines known3D depth, shared sprite2d QC has no manual-foreground overlap-sensitive control. R034 is project-scoped experiment code using PIL alpha_composite; not a new reusable tool or Skill change."})
    skill = Path("D:/Cloud/cloudbox-skills/.agents/skills")
    paths = [skill / "game-art-pipeline/SKILL.md", skill / "game-2d-art-pipeline/SKILL.md", skill / "game-2d-art-pipeline/scripts/GENERIC_TOOLS.md",
             prior / "contact_screen.py", BASE.parent / "R027/prepare_guides.py"]
    save(BASE / "checks/tool-survey.json", {"chosen": "Project-scoped PIL/numpy binary partition and known-overlap controls",
        "not_added": "No shared helper, new renderer framework, anatomy rig or generation fallback",
        "read_contracts": [{"path": str(p), "sha256": sha(p)} for p in paths]})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    record_event(APP, {"event_id": "R034-S01-OCCLUSION-CONTRACT", "round_id": "R034", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03",
        "stage": "design", "execution": "DONE", "verdict": "REVIEW", "operation": "固定可見前指拆分與真重疊反例控制，0產圖", "reason": "先證明合成器對遮擋有敏感性，再比較拆分是否真比整手層序提供更多證據",
        "inputs": ["METHOD.md", "evidence/experiments/R033/outcome.json"], "outputs": ["evidence/experiments/R034/contracts/trial-v1.json", "evidence/experiments/R034/inputs/source-receipt.json"],
        "checks": [{"name": "generation_budget", "verdict": "NOT_RUN", "value": 0}]})
    data = build(APP)
    print(json.dumps({"status": "CONTRACT_FIXED_BEFORE_MASKS", "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "inputs": len(rows), "image_calls": 0, "runs": len(data["runs"]), "warnings": len(data["warnings"])}))


if __name__ == "__main__":
    main()
