"""One-time source analysis from actual existing Astra observations; no generation."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
PARENT = BASE.parent / "R023"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    for group in "AD":
        job = BASE / "attempts" / f"R024-SE-F03-RIGHT-{group}-A01"
        executed = read(job / "selected-execution-evidence.json")
        assert executed["actual_image_calls"] == 1 and executed["artifact_byte_identity"]
        assert executed["actual_packet_equals_authored"] and executed["executed_script_matches_reviewed_hash"]
        assert executed["raw_sha256"] == sha(job / "raw.png")
        observed = read(BASE / "reviews" / f"astra-{group}-observations.json")
        assert observed["raw_sha256"] == executed["raw_sha256"]
    parent_script = PARENT / "measure_geometry.py"
    code = parent_script.read_text(encoding="utf-8")
    replacements = {"R023": "R024", 'for group in "AC"': 'for group in "AD"', "contracts/trial-v2.json": "contracts/trial-v1.json"}
    counts = {}
    for old, new in replacements.items():
        counts[old] = code.count(old)
        assert counts[old] > 0
        code = code.replace(old, new)
    script = BASE / "measure_geometry.py"
    with script.open("x", encoding="utf-8") as stream:
        stream.write(code)
    save(BASE / "checks/geometry-code-lineage.json", {"source": str(parent_script.relative_to(APP)),
        "source_sha256": sha(parent_script), "derived_sha256": sha(script), "literal_replacements": replacements,
        "replacement_counts": counts, "algorithm_change": False})
    argv = [sys.executable, str(script)]
    with (BASE / "checks/geometry-stdout.log").open("xb") as out, (BASE / "checks/geometry-stderr.log").open("xb") as err:
        run = subprocess.run(argv, stdout=out, stderr=err)
    save(BASE / "checks/geometry-execution.json", {"argv": argv, "exit_code": run.returncode})
    assert run.returncode == 0
    report = read(BASE / "checks/geometry-report.json")
    ratios = {}
    for group, row in report["groups"].items():
        blade, hilt = row["lengths"]["guard_tip"], row["lengths"]["pommel_guard"]
        ratios[group] = {"guide_blade_to_hilt": blade["expected"] / hilt["expected"],
            "actual_blade_to_hilt": blade["value"] / hilt["value"],
            "estimated_ratio_interval": [blade["estimated_interval"][0] / hilt["estimated_interval"][1],
                blade["estimated_interval"][1] / hilt["estimated_interval"][0]]}
    save(BASE / "checks/weapon-ratio-diagnostic.json", {"id": "R024-PREPLANNED-RATIO-DIAGNOSTIC",
        "status": "DIAGNOSTIC_NOT_ADOPTION_GATE", "geometry_report_sha256": sha(BASE / "checks/geometry-report.json"),
        "geometry": "Rigid straight collinear blade and hilt share the same axial projection factor under orthographic view; uniform scale/translation preserve their length ratio",
        "limits": "Same endpoints reused, not independent evidence; does not infer causal reference influence, true wrist position, finger contact or3D reachability",
        "groups": ratios, "new_image_calls": 0})
    # Reconstruct the original bytes plus only this trial's completed-job additions.
    hold_path = APP / "runtime/generation-hold.json"
    current_bytes = hold_path.read_bytes()
    current = json.loads(current_bytes)
    original_bytes = (BASE / "contracts/hold-before-R024.json").read_bytes()
    original = json.loads(original_bytes)
    jobs = [f"R024-SE-F03-RIGHT-{g}-A01" for g in "AD"]
    expected = json.loads(current_bytes)
    for job in jobs:
        assert job in expected["allowed_trial_jobs"] and job not in expected["completed_trial_jobs"]
        del expected["allowed_trial_jobs"][job]
        expected["completed_trial_jobs"].append(job)
    anchor = b'"R023-SE-F03-RIGHT-C-A01"'
    assert original_bytes.count(anchor) == 1
    closing = original_bytes.replace(anchor, anchor + b',\r\n    "R024-SE-F03-RIGHT-A-A01",\r\n    "R024-SE-F03-RIGHT-D-A01"')
    assert json.loads(closing) == expected
    assert expected["active"] and original["active"]
    with (BASE / "contracts/hold-before-close.json").open("xb") as stream:
        stream.write(current_bytes)
    hold_path.write_bytes(closing)
    with (BASE / "contracts/hold-final-state.json").open("xb") as stream:
        stream.write(closing)
    save(BASE / "contracts/hold-close-receipt.json", {"active": True, "completed_jobs": jobs,
        "actual_image_calls": 2, "remaining_image_call_budget": 0, "current_runtime_sha256": sha(hold_path),
        "original_unrelated_bytes_preserved": True, "new_trial_requires_fresh_preflight": True})
    print(json.dumps({"groups": {g: row["source_verdict"] for g, row in report["groups"].items()},
                      "ratios": ratios, "closed_jobs": jobs}))


if __name__ == "__main__":
    main()
