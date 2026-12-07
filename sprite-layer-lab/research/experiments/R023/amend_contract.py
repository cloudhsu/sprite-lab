"""Correct inherited draft metadata before calls; retain v1 and job packets."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    old = read(BASE / "contracts/trial-v1.json")
    parent = APP / "evidence/experiments/R022/contracts/trial-v2.json"
    guide = read(parent)
    contract = {"id": "R023-PRIMARY-CONTEXT-v2", "status": "FROZEN_TRIAL", "method_used": "0.19",
        "action": "atk01", "direction": "SE", "frame": "F03", "purpose": old["purpose"],
        "groups": old["groups"], "changed_factor": old["changed_factor"],
        "fixed": ["camera/pose/native1024canvas", "original nonzero RIGHT RGBA pixels in target1",
                  "reference2/3/4 bytes and order", "same common prompt core", "completeRIGHTarm/hand/sword output grouping",
                  "same style/transparency request", "no raw cleanup before comparison", "same existing Luna session/model pin",
                  "one image call per new group, no retry"],
        "budgets": {"image_calls_per_group": 1, "total_image_calls": 2, "automatic_retries": 0},
        "execution_order": ["A", "C"], "same_executor_history": old["same_executor_history"],
        "geometry": guide["geometry"], "measurement_policy": guide["measurement_policy"],
        "raw_evaluation": guide["raw_evaluation"], "registration": guide["registration"],
        "compositing": guide["compositing"], "criteria": guide["criteria"],
        "stop": old["stop"], "transport": old["transport"],
        "input_difference_receipt": "checks/input-pixel-report.json",
        "parent_geometry_contract": {"path": parent.relative_to(APP).as_posix(), "sha256": sha(parent)},
        "historical_comparator": "R022B is historical, not the new control output",
        "owner_acceptance": "NOT_REVIEWED", "backing_image_model": None,
        "supersedes": "contracts/trial-v1.json (local R023 draft, never submitted)",
        "amendment_reason": "Remove stale parent revision fields and contradictory first3-fixed clause; only refs2/3/4 fixed while ref1 adds gray BODY",
        "recorded_at_utc": datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v2.json", contract)
    for group in "AC":
        job = BASE / "attempts" / f"R023-SE-F03-RIGHT-{group}-A01"
        assert not (job / "raw.png").exists()
        with (job / "inputs-v1-not-submitted.json").open("xb") as stream:
            stream.write((job / "inputs.json").read_bytes())
        packet = read(job / "inputs.json")
        packet["contract_path"] = "evidence/experiments/R023/contracts/trial-v2.json"
        packet["contract_sha256"] = sha(BASE / "contracts/trial-v2.json")
        (job / "inputs.json").write_bytes((json.dumps(packet, ensure_ascii=False, indent=2) + "\n").encode())
    save(BASE / "contracts/amendment-001.json", {"id": "R023-AMENDMENT-001", "image_calls_before": 0,
        "superseded_contract_sha256": sha(BASE / "contracts/trial-v1.json"), "current_contract_sha256": sha(BASE / "contracts/trial-v2.json"),
        "reason": contract["amendment_reason"], "prompt_bytes_changed": False, "reference_pixels_changed": False})
    print(json.dumps({"status": "CONTRACT_V2_FROZEN", "image_calls": 0, "contract_sha256": sha(BASE / "contracts/trial-v2.json")}))


if __name__ == "__main__":
    main()
