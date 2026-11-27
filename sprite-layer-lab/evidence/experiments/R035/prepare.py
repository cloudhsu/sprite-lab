"""A fresh alpha-aware contract, preserving the aborted R034 trial unchanged."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PRIOR = BASE.parent / "R034"
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    for name in ["inputs", "contracts", "reviews", "checks", "masks", "layers", "previews"]:
        (BASE / name).mkdir(exist_ok=False)
    rows = []
    for old in read(PRIOR / "contracts/trial-v1.json")["fixed_inputs"]:
        src = APP / old["copy"]; dst = BASE / "inputs" / src.name
        shutil.copyfile(src, dst)
        rows.append({"source": src.relative_to(APP).as_posix(), "copy": dst.relative_to(APP).as_posix(), "sha256": sha(dst)})
    for name, dest in [("reviews/astra-visible-core-observations.json", "cached-visible-core-observations.json"),
        ("checks/control-failure.json", "R034-control-failure.json"), ("checks/foreground-core-alpha.json", "R034-core-alpha.json"),
        ("contracts/trial-v1.json", "R034-trial.snapshot.json"), ("checkpoints/C001/inventory.json", "R034-C001.snapshot.json"),
        ("partition_layers.py", "R034-partition.snapshot.py")]:
        src = PRIOR / name; dst = BASE / "inputs" / dest; shutil.copyfile(src, dst)
        rows.append({"source": src.relative_to(APP).as_posix(), "copy": dst.relative_to(APP).as_posix(), "sha256": sha(dst)})
    contract = read(PRIOR / "contracts/trial-v1.json")
    contract.update(id="R035-ALPHA-AWARE-VISIBLE-CORE-v1", fixed_inputs=rows, recorded_at_utc=datetime.now(timezone.utc).isoformat())
    contract["prior_trial"] = "R034 stopped under its alpha255 requirement, real control overlap0, targetNOT_RUN;55files frozen. Never reclassify it as successful."
    contract["controls"]["synthetic_support"] = "Same radius6reference-pixel introduced magenta strip between cached upper/lower hilt probes, restricted to cached visible-core polygons with sourcealpha>0. Retain sourcealpha unchanged; magenta is deliberate known control geometry, not original hidden hilt."
    contract["controls"]["positive"] = "Composite back→known support→unchanged front using actual fractionalalpha. Independently compute float premultiplied source-over and roundto8bit. Alpha and visibleRGB max error must be <=1LSB, fixed before outputs. OriginalRGBA equality is NOT expected where added support transmits through alpha251..254; report it separately, never call original art repaired."
    contract["controls"]["mutant"] = "Same support above front; visible differences from correct order must be positive and confined to introduced support. Both order outputs must match independent source-over within1LSB. No criterion that art itself is correct."
    contract["controls"]["stop"] = "Zero actual overlap, non-sensitive mutant, outside-support changes or formulaerror>1LSB stops target. Do not modify sourcealpha or relax this bound after return."
    contract["controls"]["formula"] = "premultipliedRGB=topRGB*topAlpha+backPremultiplied*(1-topAlpha); outAlpha=topAlpha+backAlpha*(1-topAlpha). Divide byalpha whenpositive and round floor(v*255+.5); ignore RGB only when both outputalpha=0."
    contract["criteria"]["mechanical"][0] = "Positive fractional-alpha control matches independent source-over<=1LSB with actual overlap; report originalRGBA inequality rather than hide it"
    contract["criteria"]["mechanical"][1] = "Mutant difference positive and confined to introduced support; independent oracle<=1LSB for both orders"
    contract["target_observation"]["ordering"] = "Reuse exact locked R034 observations from before target masks; not fresh AI repeat. Existing Astra reviews this new control contract before outputs. No target masks were executed under R034."
    contract["design_limit"] = "Changes control validity for known fractionalalpha; does not compare alpha policies as generator-success treatments. Target splitting runs first time only if new control valid."
    contract["scope_limit"] = "Prior reference is not samecamera; target complements contain UNKNOWN, not observed rear palm. This trial may reject core-only segmentation, not certify contact or override old sourceflags."
    save(BASE / "contracts/trial-v1.json", contract)
    code = (PRIOR / "partition_layers.py").read_text("utf-8")
    start = code.index("def control_outputs("); end = code.index("\ndef png(", start)
    replacement = 'def control_outputs(reference, observed_core, line_mask):\n    from alpha_control import make_control\n    return make_control(split_rgba, visible_changed_pixels, reference, observed_core, line_mask)\n\n'
    code = code[:start]+replacement+code[end:]
    code = code.replace("R034-VISIBLE-CORE-LAYER-CONTRAST", "R035-ALPHA-AWARE-LAYER-CONTRAST")
    # Keep the inherited filename for replay compatibility; it is now a nonzero-alpha core.
    (BASE / "partition_layers.py").write_bytes(code.encode())
    save(BASE / "checks/code-lineage.json", {"source": "R034/partition_layers.py", "source_sha256": sha(PRIOR / "partition_layers.py"),
        "new_sha256": sha(BASE / "partition_layers.py"), "delta": "Control function delegates to separate independentlycomputed fractionalalpha oracle; reportID only. Target partition and fixed mapping code unchanged.",
        "legacy_control_mask_filename": "reference-opaque-core-mask.png now denotes nonzero-alpha observable core; label explicitly in viewer and documentation",
        "new_generation_calls": 0})
    save(BASE / "inputs/source-receipt.json", {"base_commit": "3a33fc2d68f20649345d0e54a59189f7da15365e", "inputs": rows,
        "same_goal_phase_uncommitted_frozen_R034": sha(PRIOR / "checkpoints/C001/inventory.json"), "image_calls": 0,
        "current_model": "NOT_INVOKED", "backing_image_model": None, "observations": "Cached actual existing Astra R034 regions, no new native annotation or independence claim"})
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    record_event(APP, {"event_id": "R035-S01-ALPHA-AWARE-CONTROL", "round_id": "R035", "actor": "root", "action": "atk01", "direction": "SE", "frame": "F03",
        "stage": "design", "execution": "DONE", "verdict": "REVIEW", "operation": "新契約保留實際alpha，用獨立source-over預期驗已知控制", "reason": "R034無alpha255核心而停止；不改舊條件，不把alpha壓成255",
        "inputs": ["METHOD.md", "evidence/experiments/R034/outcome.json"], "outputs": ["evidence/experiments/R035/contracts/trial-v1.json", "evidence/experiments/R035/inputs/source-receipt.json"], "checks": [{"name": "image_calls", "verdict": "NOT_RUN", "value": 0}]})
    data = build(APP)
    print(json.dumps({"status": "NEW_CONTRACT_PREPARED", "contract_sha256": sha(BASE / "contracts/trial-v1.json"), "inputs": len(rows), "runs": len(data["runs"]), "image_calls": 0}))


if __name__ == "__main__":
    main()
