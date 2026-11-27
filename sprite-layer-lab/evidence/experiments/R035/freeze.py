"""Freeze the actual trial after visual disposition and shared-viewer verification."""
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
    assert browser["status"]=="PASS" and browser["entries"][1]["verdict"]=="FAIL_PARTITION_ARTIFICIAL_SEAMS"
    assert read(BASE / "checks/unit-result.json")["exit_code"]==0
    assert read(BASE / "checks/preservation.json")["status"]=="PASS"
    replay = list((BASE / "checks").glob("replay-*/replay.json")); assert len(replay)==1 and len(read(replay[0])["outputs"])==26
    for row in read(BASE / "contracts/trial-v1.json")["fixed_inputs"]:
        assert sha(APP / row["source"])==row["sha256"]==sha(APP / row["copy"])
    assert sha(APP / "runtime/generation-hold.json")==sha(BASE / "inputs/hold-before.json")
    assert sha(APP / "METHOD.md")==sha(BASE / "inputs/METHOD-after-0.25.snapshot.md")
    assert sha(BASE / "inputs/cached-visible-core-observations.json")==sha(BASE / "reviews/astra-visible-core-observations.json")
    shutil.copyfile(APP.parent / "tests/test_r035_fractional_alpha_control.py", BASE / "checks/test-r035.snapshot.py")
    save(BASE / "checks/final-validation.json", {"status":"PASS","standard_tests":111,"exact_replay_outputs":26,
        "original_and_copied_inputs_equal":18,"cached_observations_exact":True,"generation_hold_unchanged":True,
        "prior_catalog_versions_equal":91,"prior_public_TXT_PNG_equal":294,"extra_root_TXT_equal":1,"prior_frozen_inventories_equal":18,
        "new_viewer_entries":2,"diagnostic_inspections":13,"R034":"ABORTED_CONTROL_TARGET_NOT_RUN","R035":"CONTROL_SUPPORTED_THREE_PARTITIONS_REJECTED",
        "method_used":"0.24","method_after":"0.25","image_calls":0,"new_final_characters":0,"new_animations":0,
        "owner_acceptance":"NOT_REVIEWED","new_journal":"L043_PENDING_SEPARATE_PUBLICATION_WORKFLOW"})
    checkpoint = BASE / "checkpoints/C001";checkpoint.mkdir(parents=True)
    files = [{"path":p.relative_to(BASE).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in sorted(BASE.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and "checkpoints" not in p.relative_to(BASE).parts]
    save(checkpoint / "inventory.json", {"id":"R035-C001","status":"FROZEN_CONTROL_SUPPORTED_PARTITIONS_REJECTED",
        "recorded_at_utc":datetime.now(timezone.utc).isoformat(),"method_used":"0.24","method_after":"0.25",
        "image_calls":0,"target_scenarios":3,"AI_rejected_partitions":3,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED",
        "files":files,"corrections":"Append amendments, never rewrite frozen sources"})
    print(json.dumps({"status":"FROZEN","source_files":len(files),"inventory_sha256":sha(checkpoint / "inventory.json")}))


if __name__=="__main__":main()
