"""Bind the actual consumed cached observations to contract inputs, before outputs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    contract = BASE / "contracts/trial-v1.json"
    assert sha(contract) == "d4d599218dbdb11181f5392511f1c3cc5e1ebba90723b5be7bf8f63f4125a1c1"
    assert not (BASE / "checks/occlusion-report.json").exists()
    cached = BASE / "inputs/cached-visible-core-observations.json"
    target = BASE / "reviews/astra-visible-core-observations.json"
    assert not target.exists(); shutil.copyfile(cached, target); assert sha(cached) == sha(target)
    save(BASE / "reviews/astra-protocol-review.json", {"approved": True, "contract_sha256": sha(contract),
        "source": "Actual existing Astra R035 protocol response; root transcription",
        "sources_verified": 18, "condition": "Actual consumed observations must byte-match bound cached input",
        "condition_implemented_before_execution": True, "consumed_and_cached_sha256": sha(cached),
        "code_delta": "One explicit cached-byte-hash assertion; no polygons, formula or target partition changes",
        "labels": "Viewer names reference mask sourcealpha>0; binary mask255 does not mean sourcealpha255",
        "scope": "PASS supports compositor math only; artificial polygon cuts reject target partition, oldUNKNOWN and falseflags unchanged"})
    save(BASE / "checks/observation-lock.json", {"status": "CACHED_OBSERVATIONS_LOCKED_BEFORE_NEW_MASKS", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "contract_sha256": sha(contract), "observations_sha256": sha(target), "cached_input_sha256": sha(cached),
        "driver_sha256": sha(BASE / "partition_layers.py"), "alpha_control_sha256": sha(BASE / "alpha_control.py"),
        "fresh_AI_native_annotations": 0, "image_calls": 0})
    save(BASE / "checks/cached-binding-correction.json", {"status": "CONDITION_CLOSED_BEFORE_EXECUTION",
        "reason": "Actual Astra review requested direct binding of consumed observations, not just a new lock file",
        "prior_driver_sha256": json.loads((BASE / "checks/code-lineage.json").read_text("utf-8"))["new_sha256"],
        "final_driver_sha256": sha(BASE / "partition_layers.py"), "cached_and_consumed_equal": True})
    print("Cached observation hash condition satisfied; no new annotation")


if __name__ == "__main__":
    main()
