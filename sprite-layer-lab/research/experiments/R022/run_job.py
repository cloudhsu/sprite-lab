"""R022-only dispatch guard; the existing invoker resumes the existing Luna role.

No image API fallback, automatic retry, cleanup, transform, or new session.
Raw CLI event/stderr streams are captured by invoke_luna.py; this wrapper also
captures its stdout/stderr before execution. All files are write-once.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def validate(group):
    if group not in ("A", "B"):
        raise ValueError("Expected group A or B")
    proof_path = BASE / "contracts/preflight-v1.json"
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    if proof["status"] != "MODEL_TRIAL_ALLOWED":
        raise ValueError("Missing reviewed trial allowance")
    for item in proof["bound_files"]:
        path = PROJECT / item["path"]
        path.resolve().relative_to(PROJECT.resolve())
        if sha(path) != item["sha256"]:
            raise ValueError("Reviewed input changed: " + item["path"])
    job = BASE / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01"
    hold = json.loads((PROJECT / "runtime/generation-hold.json").read_text())
    allowance = hold["allowed_trial_jobs"][job.name]
    if (PROJECT / allowance["preflight"]).resolve() != proof_path.resolve():
        raise ValueError("Wrong allowance destination")
    if sha(proof_path) != allowance["preflight_sha256"]:
        raise ValueError("Preflight changed")
    for marker in ("request.json", "submitted-wrapper.txt", "raw.png", "dispatch.json",
                   "dispatch-stdout.log", "dispatch-stderr.log"):
        if (job / marker).exists():
            raise ValueError("Attempt already started; inspect evidence, never retry: " + marker)
    if group == "B":
        first = BASE / "attempts/R022-SE-F03-RIGHT-A-A01"
        if not (first / "execution.json").exists():
            raise ValueError("A must finish before B; no overlapping session turns")
        continuation = json.loads((BASE / "checks/continue-B.json").read_text())
        if continuation["status"] != "EXACT_CALL_MAPPED" or continuation["actual_image_calls_A"] != 1:
            raise ValueError("Stop if A tool or exact-call mapping is unknown")
        if continuation["raw_sha256_A"] != sha(first / "raw.png"):
            raise ValueError("A mapping receipt no longer matches its raw bytes")
    inputs = json.loads((job / "inputs.json").read_text())
    for ref in inputs["references"]:
        if sha(Path(ref["path"])) != ref["sha256"]:
            raise ValueError("Reference bytes changed")
    return job


def main():
    group = sys.argv[1]
    job = validate(group)
    if "--check" in sys.argv[2:]:
        print(json.dumps({"group": group, "status": "GUARD_PASS_NO_DISPATCH"}))
        return
    argv = [sys.executable, str(PROJECT / "tools/invoke_luna.py"), str(job)]
    with (job / "dispatch.json").open("x", encoding="utf-8") as output:
        json.dump({"group": group, "argv": argv, "launcher_sha256": sha(Path(__file__)),
                   "automatic_retry": False}, output, indent=2)
    with (job / "dispatch-stdout.log").open("xb") as out, (job / "dispatch-stderr.log").open("xb") as err:
        result = subprocess.run(argv, cwd=PROJECT, stdout=out, stderr=err,
                                creationflags=subprocess.CREATE_NO_WINDOW)
    print(json.dumps({"group": group, "invoker_exit": result.returncode,
                      "raw_exists": (job / "raw.png").is_file()}))
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
