"""Root archive of R024 after actual existing Astra source review; no art promotion."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
R = APP / "evidence/experiments/R024"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    assert not (R / "checkpoints/C001").exists()
    reviewed = ["finish_source.py", "measure_geometry.py", "presentation.py", "reviews/astra-A-observations.json",
        "reviews/astra-D-observations.json", "checks/geometry-report.json", "checks/weapon-ratio-diagnostic.json",
        "outcome.json", "WORKFLOW.md", "STATISTICS.md", "ASSESSMENT.md", "REPRODUCE.md", "contracts/hold-close-receipt.json"]
    review = {"id":"R024-ASTRA-SOURCE-FINAL", "status":"SOURCE_TRIAL_FREEZE_APPROVED",
        "source":"Actual existing /root/astra_art_review final response, root transcription",
        "findings":"No source archive or attribution blocker; literal code substitutions only; two calls, two rejected sources, no final character",
        "ratio":"A2.77 D2.70 intervals overlap and both far below4.67; no general effect inference",
        "hold":"Actual runtime hash matches closure receipt, active with no R024 allowance",
        "reviewed_files":[{"path":name,"sha256":sha(R/name)} for name in reviewed],
        "next_priority":"Predeclared guide-only fixed viewport; completeRIGHT grouping retained; no calls authorized by this method-only review",
        "owner_acceptance":"NOT_REVIEWED"}
    save(R/"reviews/astra-final-review.json", review)
    sys.path.insert(0,str(APP/"tools"))
    from record_workflow_step import record_event
    record_event(APP,{"event_id":"R024-S06-ARCHIVE-TRIAL", "round_id":"R024", "actor":"root+existing Astra",
        "action":"atk01", "direction":"SE", "frame":"CLIP", "stage":"archive", "archive_scope":"TRIAL",
        "execution":"DONE", "verdict":"REVIEW", "operation":"Freeze two rejected source candidates with independent source review",
        "reason":"Source pair complete; combined L037 publication and integration checks remain outside frozen round",
        "inputs":["evidence/experiments/R024/reviews/astra-final-review.json"],
        "outputs":["evidence/experiments/R024/outcome.json","evidence/experiments/R024/WORKFLOW.md","evidence/experiments/R024/contracts/hold-final-state.json"],
        "checks":[{"name":"source_geometry", "verdict":"FAIL", "value":"0/2"},{"name":"owner_acceptance", "verdict":"NOT_RUN"}]})
    files=sorted(p for p in R.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(R).parts and "__pycache__" not in p.parts)
    checkpoint=R/"checkpoints/C001"
    checkpoint.mkdir(parents=True)
    inventory={"id":"R024-C001", "status":"LOCAL_FROZEN_REJECTED_SOURCE_TRIAL", "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(R).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],
        "image_calls":2,"retained_raw_sources":2,"new_final_frames":0,"input_preparation_masks":1,"new_formal_output_masks":0,
        "owner_acceptance":"NOT_REVIEWED","corrections":"Append amendment outside frozen files; never rewrite retained sources or inventory"}
    save(checkpoint/"inventory.json",inventory)
    assert all(sha(R/f["path"])==f["sha256"] for f in inventory["files"])
    evolution=APP/"evolution.jsonl"
    assert read_last(evolution)["event_id"]=="EV-053"
    with evolution.open("a",encoding="utf-8") as stream:
        stream.write(json.dumps({"event_id":"EV-054", "recorded_at_utc":datetime.now(timezone.utc).isoformat(),
            "type":"R024_REF3_HALF_SIZE_REJECTED", "method_used":"0.19", "record":"evidence/experiments/R024/outcome.json",
            "image_calls":2,"raw_images":2,"source_geometry_pass":0,"source_geometry_fail":2,"new_final_frames":0,
            "owner_acceptance":"NOT_REVIEWED","next":"Guide-only predeclared viewport trial, NOT_RUN"},ensure_ascii=False)+"\n")
    save(BASE/"checks/R024-archive.json",{"status":"PASS","files_checked":len(files),"inventory_sha256":sha(checkpoint/"inventory.json"),"new_final_frames":0})
    print(json.dumps({"status":"FROZEN","files":len(files),"inventory_sha256":sha(checkpoint/"inventory.json")}))


def read_last(path):
    return json.loads(path.read_text(encoding="utf-8").splitlines()[-1])


if __name__=="__main__":
    main()
