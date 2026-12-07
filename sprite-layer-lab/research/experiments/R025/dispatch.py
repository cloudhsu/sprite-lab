"""R025 write-once dispatch preparation for the existing GUI writer, no CLI/API.

This validator never calls a generator. Root sends its returned MCP envelope and
reads the real same-session turn; ambiguous delivery is inspected, never resent.
"""
from pathlib import Path
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def validate(group):
    if group not in ("A", "V"):
        raise ValueError("Expected A or V")
    job = BASE / "attempts" / f"R025-SE-F03-RIGHT-{group}-A01"
    proof_path = BASE / "contracts/preflight-v1.json"
    proof = read(proof_path)
    if proof["status"] != "MODEL_TRIAL_ALLOWED":
        raise ValueError("Trial not reviewed")
    hold = read(APP / "runtime/generation-hold.json")
    allowance = hold["allowed_trial_jobs"][job.name]
    if (APP / allowance["preflight"]).resolve() != proof_path.resolve() or sha(proof_path) != allowance["preflight_sha256"]:
        raise ValueError("Wrong preflight allowance")
    for item in proof["bound_files"]:
        path = (APP / item["path"]).resolve()
        path.relative_to(APP.resolve())
        if sha(path) != item["sha256"]:
            raise ValueError("Reviewed bytes changed: " + item["path"])
    actor = read(APP / "actors.json")["luna"]
    if actor["session_id"] != proof["session_id"] or actor["requested_model"] != proof["requested_model"]:
        raise ValueError("Existing role identity changed")
    for name in ("dispatch.json", "raw.png", "gui-result.json"):
        if (job / name).exists():
            raise ValueError("Attempt already started; inspect same turn, never retry")
    packet, inputs = read(job / "tool-packet.json"), read(job / "inputs.json")
    if packet["prompt"] != (job / "prompt.txt").read_text(encoding="utf-8") or packet["transparent_background"] is not True:
        raise ValueError("Actual tool packet differs from authored request")
    expected = [v["path"] for v in inputs["references"]]
    if packet["referenced_image_paths"] != expected or len(expected) != 4:
        raise ValueError("Wrong ordered reference packet")
    for item in inputs["references"]:
        path = Path(item["path"]).resolve()
        path.relative_to((BASE / "inputs").resolve())
        if sha(path) != item["sha256"]:
            raise ValueError("Reference bytes changed")
    if group == "V":
        prior = BASE / "attempts/R025-SE-F03-RIGHT-A-A01/raw.png"
        receipt = read(BASE / "checks/continue-V.json")
        if receipt["status"] != "EXACT_CALL_MAPPED" or receipt["actual_image_calls_A"] != 1 or receipt["raw_sha256_A"] != sha(prior):
            raise ValueError("A exact-call mapping unknown or changed")
    return job, proof


def main():
    group = sys.argv[1]
    job, proof = validate(group)
    if "--dispatch" not in sys.argv[2:]:
        print(json.dumps({"status": "GUARD_PASS_NO_DISPATCH", "group": group}))
        return
    envelope = read(job / "dispatch-message.json")
    if envelope["threadId"] != proof["session_id"] or len(envelope["prompt"].encode()) > 1000:
        raise ValueError("Wrong recipient or oversized message")
    with (job / "dispatch.json").open("x", encoding="utf-8") as stream:
        json.dump({"state": "PREPARED_FOR_MCP_SEND", "existing_session": proof["session_id"],
                   "envelope_sha256": sha(job / "dispatch-message.json"), "packet_sha256": sha(job / "tool-packet.json"),
                   "requested_image_calls": 1, "actual_image_calls": None, "automatic_retry": False}, stream, indent=2)
    print(json.dumps(envelope))


if __name__ == "__main__":
    main()
