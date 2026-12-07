"""Pre-register a zero-generation reference/visibility calibration, before analysis."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
SOURCE = BASE.parent / "R004/variants/V05"
PRIOR = BASE.parent / "R031"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    for name in ("inputs", "contracts", "reviews", "checks", "previews"):
        (BASE / name).mkdir(exist_ok=False)
    pairs = [(SOURCE / "model/F03-mesh.json", "F03-mesh.json"), (SOURCE / "model/rig-v5.json", "rig-v5.json"),
        (SOURCE / "projection/camera.json", "camera.json"), (BASE.parent / "R004/pose3d_renderer.py", "pose3d_renderer.py"),
        (BASE.parent / "R004/build_3d_guides_v05.py", "guide-construction.snapshot.py"),
        (PRIOR / "inputs/01-target1024.png", "unmarked-near192-to1024.png"), (PRIOR / "inputs/01-canonical-arm1024.png", "unmarked-canonical1024.png"),
        (PRIOR / "measurement_core.py", "legacy-measurement-core.snapshot.py"), (PRIOR / "contracts/trial-v1.json", "legacy-trial.snapshot.json"),
        (PRIOR / "reviews/astra-A-observations.json", "prior-A-observations.snapshot.json"), (PRIOR / "reviews/astra-B-observations.json", "prior-B-observations.snapshot.json"),
        (APP / "METHOD.md", "METHOD-used.snapshot.md"), (APP / "runtime/generation-hold.json", "hold-before.json")]
    records = []
    for source, name in pairs:
        destination = BASE / "inputs" / name; shutil.copyfile(source, destination)
        assert sha(source) == sha(destination)
        records.append({"source": source.relative_to(APP).as_posix(), "copy": destination.relative_to(APP).as_posix(), "sha256": sha(destination)})
    legacy = read(PRIOR / "contracts/trial-v1.json")
    contract = {"id": "R032-REFERENCE-SEMANTICS-CALIBRATION-v1", "status": "FROZEN_TRIAL", "method_used": "0.23", "lab": "layer", "action": "atk01", "direction": "SE", "frame": "F03",
        "hypothesis": "The image sleeve-root cut-face/elbow-bend proxies may not be interchangeable with projected3D joint centers; unchanged guide known-answer checks can expose visibility/semantic limitations.",
        "reason": "R030B and R031A/B have supported root/elbow locations but upperarm intervals remainUNKNOWN; preserve those verdicts and first calibrate reference semantics before generating more candidates.",
        "fixed_inputs": records, "primary_cases": 1,
        "budgets": {"image_generation_calls": 0, "new_roles": 0, "new_final_characters": 0, "new_animations": 0},
        "hold_policy": "Keep runtime generation-hold byte-identical; install no allowances and invoke no Luna/image tools.",
        "controls": {
            "algebraic_joint_cap_center": "Identify id11 cylinder by22vertices; its first/second cap centers must equal rig Rshoulder/Relbow. Orthographic projected ring mean equals projected center within1e-8 canonical units.",
            "coordinate_convention": "Renderer samples raster boundary coordinates atindex+.5. Report boundary512, boundary1024=2*boundary512, center-index1024=boundary1024-.5 separately. Compare legacy targets to both; never silently shift old targets or observations.",
            "known_marker_positive": "After unmarked observations are locked, render explicitly diagnostic center markers from exact projected center-index coordinates. Feed exact designed marker centers through unchanged old mapper/measurer as algebraic positive control, not human/anatomy certification.",
            "unmarked_guide_transfer": "Existing Astra reads untouched fixed192 guide using original sleeve-root/elbow image definitions. Evaluate with unchanged legacy criteria. Missing features/unknown points staynull; do not substitute exact3D points.",
            "surface_semantics": "Report cap center, lower projected ring extreme and any actually visible surface separately; optional image cutface center/rim observations cannot replace primary sleeve_root or be relabeled joints."},
        "legacy_geometry": legacy["geometry"], "legacy_criteria": legacy["criteria"], "guide_mapping": {"origin": [384, 320], "side": 192},
        "observation_protocol": {"primary_source": "inputs/unmarked-near192-to1024.png", "canvas": [1024, 1024],
            "primary_definition_source": "inputs/prior-B-observations.snapshot.json observed_points sleeve_root/elbow evidence, with priorA wording retained for context",
            "primary_points": ["sleeve_root", "elbow"], "optional_distinct_points": ["cutface_center_visible", "lower_rim_visible", "elbow_transition_visible"],
            "unknown": "Guide has no cloth folds or finger anatomy; if named feature or point cannot be independently localized, use null, not supplied target coordinates.",
            "ordering": "Get existing Astra unmarked observations before exposing newly rendered markers, projected feature calculations or diagnostic images. Save/hash observation file before marker generation.",
            "blinding_limit": "Reviewer has seen expected pose and old target numbers in prior work; not blind. New marker withholding reduces extra anchoring only."},
        "criteria": {"world_center_identity_epsilon": 1e-10, "projected_ring_center_epsilon": 1e-8, "legacy_rounding_coordinate_epsilon": .0051,
            "old_position_tolerance": 12, "old_projected_length_relative_tolerance": .15,
            "interpretation": "Unmarked UNKNOWN is an observability/calibration limitation, not automatic false-failure proof. A surface/center difference does not prove generated art correct. Old UNKNOWN/FAIL and adoption0 remain unchanged."},
        "analysis_order": ["Contract and inputs fixed", "Astra protocol review", "Unmarked guide observation saved/hash locked", "Algebraic projection, cap surface visibility and designed marker control", "Compare same old metric, document differences and limitations", "Independent existing Astra review and shared viewer/workflow"],
        "stop": ["No new generation or role replacement", "No historical point/radius/target/verdict edits or source fitting", "If geometry lineage or mapping ambiguous, recordUNKNOWN instead of inferring equality", "No promoting guide-only checks to art acceptance or8direction animation validation"],
        "owner_acceptance": "NOT_REVIEWED", "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json", contract)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=APP.parent).decode().strip()
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], cwd=APP.parent).decode().split()[0]
    assert head == remote == "524ca4ab25630e30e827b391d230051e4713d6bc"
    save(BASE / "inputs/source-receipt.json", {"id": "R032-SOURCES", "base_commit": head, "remote_main_equal": True,
        "previous_goal_turn_classification": "PROGRESS: R031 two actual fixed calls, bothUNKNOWN,143file frozen source plus retrieval amendment and L041 retained, stage projection repaired/browser-reviewed, committed/pushed/readback. Full goal remains incomplete.",
        "inputs": records, "prior_checkpoint_sha256": sha(PRIOR / "checkpoints/C001/inventory.json"), "image_calls": 0,
        "limits": "No new3D/body/anatomy model. Existing arbitrary scaffold and image observations only; no final art.",
        "model_info": {"image_model": "NOT_INVOKED", "historical_backing_image_model": None, "reviewer_role": "existing Astra"}})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    record_event(APP, {"event_id": "R032-S01-KNOWN-ANSWER-DESIGN", "round_id": "R032", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03", "stage": "design", "execution": "DONE", "verdict": "REVIEW",
        "operation": "固定零產圖的中心／可見表面量點校準契約", "reason": "三個近景來源仍未知，先檢查同位性與可觀測性，不靠改半徑或加產圖過關",
        "inputs": ["METHOD.md", "evidence/experiments/R031/outcome.json"], "outputs": ["evidence/experiments/R032/contracts/trial-v1.json", "evidence/experiments/R032/inputs/source-receipt.json"], "checks": [{"name": "image_generation_calls", "verdict": "NOT_RUN", "value": 0}]})
    data = build(APP)
    print(json.dumps({"status": "CONTRACT_FIXED_BEFORE_ANALYSIS", "image_calls": 0, "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "runs": len(data["runs"]), "stage_integrity_warnings": len(data["warnings"])}))


if __name__ == "__main__":
    main()
