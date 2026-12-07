"""Root-owned one-time archive of the rejected source trial, no art promotion."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
R = APP / "evidence/experiments/R022"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    checkpoint = R / "checkpoints/C001"
    assert not checkpoint.exists(), "Frozen rounds are append-only; do not refreeze"
    outcome = read(R / "outcome.json")
    browser = read(BASE / "viewer-browser.json")
    diaries = read(BASE / "browser-diaries/preview-browser.json")
    review = read(BASE / "reviews/astra-final-review.json")
    assert outcome["image_calls"] == 2 and outcome["source_geometry_pass"] == 0
    assert browser["status"] == diaries["status"] == "PASS"
    assert browser["retained_baseline_frames"] == 64 and browser["baseline_unique_content_hashes"] == 56
    assert browser["eight_direction_playback"] and diaries["topics"] == 36 and diaries["images"] == 216
    assert review["status"] == "AI_REVIEWED_CORRECTIONS_CLOSED"
    assert read(BASE / "checks/final-unit.json")["exit_code"] == 0
    assert read(BASE / "checks/replay.json")["status"] == "PASS"
    assert read(BASE / "checks/preservation.json")["prior_TXT_PNG_byte_hash_equal"] == 245
    hold = read(APP / "runtime/generation-hold.json")
    assert hold["active"] and all(f"R022-SE-F03-RIGHT-{g}-A01" not in hold["allowed_trial_jobs"] for g in "AB")
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    outputs = ["evidence/experiments/R022/outcome.json", "evidence/experiments/R022/WORKFLOW.md",
               "evidence/experiments/R022/STATISTICS.md", "evidence/experiments/R022/REPRODUCE.md",
               "evidence/experiments/R022/model-info.json", "evidence/experiments/R022/contracts/hold-final-state.json",
               "evidence/publications/DEVLOG-20261127-R022/reviews/astra-final-review.json"]
    print(record_event(APP, {"event_id": "R022-S10-ARCHIVE-TRIAL", "round_id": "R022", "actor": "root",
        "action": "atk01", "direction": "SE", "frame": "CLIP", "stage": "archive", "archive_scope": "TRIAL",
        "execution": "DONE", "verdict": "REVIEW", "operation": "Archive two rejected complete source candidates and one reviewed draft",
        "reason": "One paired source case completed; no formal new frame or animation; original baseline retained",
        "inputs": ["evidence/experiments/R022/reviews/astra-final-review.json"], "outputs": outputs,
        "checks": [{"name": "source_geometry", "verdict": "FAIL", "value": "0/2"},
                   {"name": "stored_source_replay", "verdict": "PASS", "source": "evidence/publications/DEVLOG-20261127-R022/checks/replay.json"},
                   {"name": "owner_acceptance", "verdict": "NOT_RUN"}]} )["status"])
    files = [p for p in R.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(R).parts
             and "__pycache__" not in p.parts and not p.name.endswith(".pending")]
    checkpoint.mkdir(parents=True)
    inventory = {"id": "R022-C001", "status": "LOCAL_FROZEN_REJECTED_SOURCE_TRIAL",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": [{"path": p.relative_to(R).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size} for p in sorted(files)],
        "image_calls": 2, "retained_raw_sources": 2, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED",
        "corrections": "Append in a new amendment/round; never rewrite this inventory or its retained sources"}
    save(checkpoint / "inventory.json", inventory)
    for item in inventory["files"]:
        assert sha(R / item["path"]) == item["sha256"]
    evolution = APP / "evolution.jsonl"
    last = json.loads(evolution.read_text(encoding="utf-8").splitlines()[-1])
    assert last["event_id"] == "EV-051"
    with evolution.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"event_id": "EV-052", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
            "type": "R022_REJECTED_SOURCE_PAIR_L036_REVIEWED", "method_after": "0.19",
            "record": "evidence/experiments/R022/outcome.json", "image_calls": 2, "raw_images": 2,
            "source_geometry_pass": 0, "source_geometry_fail": 2, "new_final_frames": 0,
            "new_posts": 1, "new_cards": 6, "publication_state": "draft", "owner_acceptance": "NOT_REVIEWED"}, ensure_ascii=False) + "\n")
    save(BASE / "archive-audit.json", {"status": "PASS", "checkpoint": (checkpoint / "inventory.json").relative_to(APP).as_posix(),
        "inventory_sha256": sha(checkpoint / "inventory.json"), "files_checked": len(files),
        "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED"})
    print(json.dumps({"status": "FROZEN", "files": len(files), "inventory_sha256": sha(checkpoint / "inventory.json")}))


if __name__ == "__main__":
    main()
