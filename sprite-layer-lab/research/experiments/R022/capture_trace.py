"""Capture only R022 image call code/context from the explicitly reused Luna.

Never copy the whole session or image base64. Provider identity is not inferred
from the orchestration model configuration. Existing evidence is write-once.
"""
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parent
TRACE = Path(r"C:\Users\cloud_hsu\.codex\sessions\2026\11\18\rollout-2026-11-18T10-31-30-01a1ec7e-b958-7c41-a61c-63f19eba1669.jsonl")
TURNS = {"A": "01a21c84-2150-7f21-a580-adc14c608e7a", "B": "01a21c92-01c0-7661-8240-e3d4c70de5e1"}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    current = None
    selected = {g: {"calls": [], "context": None} for g in TURNS}
    for line in TRACE.open(encoding="utf-8"):
        row = json.loads(line)
        payload = row.get("payload", {})
        if row.get("type") == "turn_context":
            current = next((g for g, tid in TURNS.items() if payload.get("turn_id") == tid), None)
            if current:
                selected[current]["context"] = {k: payload.get(k) for k in ("turn_id", "cwd", "model", "model_provider_id")}
        if current and payload.get("type") == "custom_tool_call" and "image_gen__imagegen(" in payload.get("input", ""):
            selected[current]["calls"].append({"timestamp": row["timestamp"],
                "type": payload["type"], "call_id": payload["call_id"], "name": payload["name"], "input": payload["input"]})
    for group, observed in selected.items():
        assert len(observed["calls"]) == 1, (group, "Expected one actual orchestration image call")
        job = BASE / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01"
        result = json.loads((job / "gui-result.json").read_text(encoding="utf-8"))
        source = Path(result["raw_source"])
        assert sha(source) == sha(job / "raw.png") == result["raw_sha256"]
        row = {"id": f"R022-{group}-SELECTED-EXECUTION-EVIDENCE", "source_session_trace": str(TRACE),
               "scope": "Only this explicit turn context and its one image-generation orchestration code; no full session copy",
               "turn_context": observed["context"], "calls": observed["calls"],
               "artifact_source": str(source), "raw_sha256": sha(source), "artifact_byte_identity": True,
               "provider_returned_model": None, "backing_image_model": None,
               "model_limits": "turn_context.model is configured orchestration model, not backing image provider identity",
               "actual_image_calls": 1, "requested_canvas": [1024, 1024], "returned_canvas": result["dimensions"]}
        with (job / "selected-execution-evidence.json").open("x", encoding="utf-8") as stream:
            json.dump(row, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(json.dumps({g: {"calls": len(v["calls"]), "model_config": v["context"]["model"]} for g, v in selected.items()}))


if __name__ == "__main__":
    main()
