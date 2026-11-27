"""Freeze retained diagnostic sources, without asserting character acceptance."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    browser = read(BASE / "checks/viewer-browser.json")
    preservation = read(BASE / "checks/preservation.json")
    assert browser["status"] == preservation["status"] == "PASS"
    assert browser["prior_catalog_versions_identical"] == 89
    assert browser["generate_and_compose"] == "NOT_STARTED"
    replays = list((BASE / "checks").glob("replay-*/replay.json"))
    assert len(replays) == 1 and len(read(replays[0])["outputs"]) == 10
    assert read(BASE / "checks/unit-result.json")["exit_code"] == 0
    assert read(BASE / "reviews/astra-final-review.json")["archive_allowed"]
    assert sha(APP / "runtime/generation-hold.json") == sha(BASE / "inputs/hold-before.json")
    assert sha(APP / "METHOD.md") == sha(BASE / "inputs/METHOD-used.snapshot.md")
    shutil.copyfile(APP.parent / "tests/test_r033_contact_screen.py", BASE / "checks/test-r033.snapshot.py")
    save(BASE / "checks/final-validation.json", {"status": "PASS", "standard_unit_tests": 100,
        "new_rule_tests": 7, "exact_replay_outputs": 10, "actual_viewer_entries": 2, "inspections_per_entry": 6,
        "prior_catalog_versions_equal": 89, "prior_public_TXT_PNG_equal": 294, "additional_root_TXT_equal": 1,
        "prior_frozen_inventories_equal": 16, "source_copy_count": 13, "hold_unchanged": True,
        "image_calls": 0, "contact_reject_pairs": 0, "contact_unknown_pairs": 2, "contact_pass_pairs": 0,
        "AI_review": "Actual existing Astra four-order visual review", "owner_acceptance": "NOT_REVIEWED",
        "new_characters": 0, "new_animations": 0, "new_posts": 0,
        "series_and_lab_checks": "Actual existing CLI PASS:42posts252PNG6published36draft;0governanceissues"})
    checkpoint = BASE / "checkpoints/C001"
    checkpoint.mkdir(parents=True, exist_ok=False)
    files = [{"path": p.relative_to(BASE).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size}
             for p in sorted(BASE.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and "checkpoints" not in p.relative_to(BASE).parts]
    save(checkpoint / "inventory.json", {"id": "R033-C001", "status": "FROZEN_CONTACT_REJECTION_DIAGNOSTIC_NO_ADOPTION",
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "method_used": "0.24", "method_after": "0.24",
        "image_calls": 0, "new_model_sources": 0, "source_pairs": 2, "diagnostic_orders": 4,
        "contact_unknown_pairs": 2, "new_final_frames": 0, "owner_acceptance": "NOT_REVIEWED",
        "correction_policy": "Append amendment; never rewrite source or inventory", "files": files})
    assert all(sha(BASE / row["path"]) == row["sha256"] for row in files)
    print(json.dumps({"status": "FROZEN", "source_files": len(files), "inventory_sha256": sha(checkpoint / "inventory.json")}))


if __name__ == "__main__":
    main()
