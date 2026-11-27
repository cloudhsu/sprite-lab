"""Freeze exact candidate after standard tests; never activates generation itself."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    review = BASE / "reviews/astra-guide-review.json"
    assert json.loads(review.read_text("utf-8"))["status"] == "GUIDES_AND_TRIAL_PREPARATION_APPROVED"
    result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=APP.parent, capture_output=True)
    for name, data in [("stdout", result.stdout), ("stderr", result.stderr)]:
        with (BASE / "checks" / ("preflight-unit." + name + ".log")).open("xb") as stream: stream.write(data)
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    files = [p for folder in ("inputs", "contracts", "attempts") for p in (BASE / folder).rglob("*") if p.is_file()]
    files += list(BASE.glob("*.py"))
    files += [review, APP / "actors.json", APP / "METHOD.md", APP.parent / "tests/test_r030_arm_viewport.py", BASE.parent / "R027/check_assembly_eligibility.py"]
    files += [p for p in (BASE / "checks").iterdir() if p.is_file()]
    value = {"id": "R031-PREFLIGHT-CANDIDATE-v1", "status": "PENDING_EXISTING_ASTRA_EXACT_REVIEW", "session_id": "01a1ec7e-b958-7c41-a61c-63f19eba1669", "requested_model": "gpt-6-luna", "backing_image_model": None,
        "job_ids": {g: f"R031-SE-F03-ARM_HAND-{g}-A01" for g in "AB"}, "budget": {"total_image_calls": 2, "per_job": 1, "automatic_retry": 0},
        "bound_files": [{"path": p.relative_to(APP).as_posix() if p.is_relative_to(APP) else "../" + p.relative_to(APP.parent).as_posix(), "sha256": sha(p)} for p in sorted(set(files))]}
    # Guard deliberately restricts bound paths to APP. Test script is an external,
    # separately hashed receipt source; its completed output logs are bound here.
    value["external_test_source"] = {"path": "tests/test_r030_arm_viewport.py", "sha256": sha(APP.parent / "tests/test_r030_arm_viewport.py")}
    value["bound_files"] = [r for r in value["bound_files"] if not r["path"].startswith("../")]
    with (BASE / "contracts/preflight-candidate-v1.json").open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")
    print(json.dumps({"status": value["status"], "bound_files": len(value["bound_files"]), "candidate_sha256": sha(BASE / "contracts/preflight-candidate-v1.json"), "unit_exit": result.returncode, "image_calls": 0}))


if __name__ == "__main__":
    main()
