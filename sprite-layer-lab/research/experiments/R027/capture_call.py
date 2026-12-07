"""Capture only this round's exact call event, independently verify saved raw."""
from pathlib import Path
import argparse
import hashlib
import json
import re
from dispatch import JOBS

BASE = Path(__file__).resolve().parent
TRACE = Path(r"C:\Users\cloud_hsu\.codex\sessions\2026\11\18\rollout-2026-11-18T10-31-30-01a1ec7e-b958-7c41-a61c-63f19eba1669.jsonl")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("group", choices=list(JOBS))
    parser.add_argument("turn")
    args = parser.parse_args()
    job = BASE / "attempts" / JOBS[args.group]
    result = json.loads((job / "gui-result.json").read_text(encoding="utf-8"))
    packet = json.loads((job / "tool-packet.json").read_text(encoding="utf-8"))
    assert result["actual_tool_packet"] == packet
    assert result["actual_submitted_prompt"] == (job / "prompt.txt").read_text(encoding="utf-8")
    assert result["ordered_reference_paths"] == packet["referenced_image_paths"]
    artifact = Path(result["raw_source"])
    assert sha(artifact) == sha(job / "raw.png") == result["raw_sha256"]
    current, context, calls, output_evidence = None, None, [], None
    for line in TRACE.open(encoding="utf-8"):
        row = json.loads(line)
        p = row.get("payload", {})
        if row.get("type") == "turn_context":
            current = p.get("turn_id")
            if current == args.turn:
                context = {k: p.get(k) for k in ("turn_id", "cwd", "model", "model_provider_id")}
        if current != args.turn:
            continue
        code = p.get("input", "")
        direct = "tools.image_gen__imagegen(" in code
        loader = "new AsyncFunction" in code and "await run(tools, store, text, generatedImage)" in code
        if p.get("type") == "custom_tool_call" and (direct or loader):
            if loader:
                match = re.search(r"const scriptPath = String.raw`([^`]+)`", code)
                assert match and Path(match[1]).resolve() == (job / "function-call.js").resolve()
                assert '"generatedImage", read.output)' in code
            calls.append({"timestamp": row["timestamp"], "call_id": p["call_id"], "code": code,
                          "execution_route": "REVIEWED_FILE_LOADER" if loader else "DIRECT_CODE"})
        if p.get("type") == "custom_tool_call_output" and calls and p.get("call_id") == calls[0]["call_id"]:
            output_evidence = {"timestamp": row["timestamp"], "exact_artifact_name_in_output": artifact.name in json.dumps(p.get("output", ""))}
    assert context and context["model"] == "gpt-6-luna", "Unexpected current role model"
    assert len(calls) == 1 and output_evidence and output_evidence["exact_artifact_name_in_output"]
    script = (job / "function-call.js").read_text(encoding="utf-8")
    if calls[0]["execution_route"] == "DIRECT_CODE":
        assert calls[0]["code"].strip() == script.strip(), "Actual direct code differs"
    proof = json.loads((BASE / "contracts/preflight-v1.json").read_text(encoding="utf-8"))
    bound = {item["path"]: item["sha256"] for item in proof["bound_files"]}
    relative_script = (job / "function-call.js").relative_to(BASE.parents[2]).as_posix()
    assert sha(job / "function-call.js") == bound[relative_script]
    assert script.count("tools.image_gen__imagegen(") == 1
    receipt = {"id": f"R027-{args.group}-SELECTED-EXECUTION", "source_trace": str(TRACE),
        "scope": "Only explicit R027 turn context and its single generation orchestration; no full session/base64 copy",
        "turn_context": context, "calls": calls, "output_evidence": output_evidence,
        "executed_script_matches_reviewed_hash": True, "executed_script_sha256": sha(job / "function-call.js"),
        "executed_script": script, "actual_packet_equals_authored": True,
        "packet_json_sha256": sha(job / "tool-packet.json"), "raw_sha256": sha(job / "raw.png"),
        "artifact_byte_identity": True, "actual_image_calls": 1,
        "provider_returned_model": None, "backing_image_model": result.get("exact_backing_image_model_if_exposed"),
        "model_limits": "Configured role model is exposed; image model/provider not attested",
        "returned_canvas": result["dimensions"]}
    save(job / "selected-execution-evidence.json", receipt)
    save(job / "gui-dispatch-receipt.json", {"session_id": "01a1ec7e-b958-7c41-a61c-63f19eba1669", "turn_id": args.turn,
        "actual_image_calls": 1, "raw_sha256": sha(job / "raw.png"), "root_artwork_inspected_before_all_jobs_sent": False})
    if args.group in ("FULL", "ARM_HAND"):
        name="continue-split.json" if args.group=="FULL" else "continue-WEAPON.json"
        save(BASE / "checks" / name, {"status":"EXACT_CALL_MAPPED", "job_key":args.group,"actual_image_calls":1,
            "raw_sha256":sha(job/"raw.png"),"actual_packet_literal_match":True,"executed_script_hash_match":True,
            "output_hint_artifact_independently_found_in_execution_output":True,"root_artwork_inspected":False})
    print(json.dumps({"status": "EXACT_CALL_MAPPED", "group": args.group, "image_calls": 1, "raw_sha256": sha(job / "raw.png"), "configured_model": context["model"]}))


if __name__ == "__main__":
    main()
