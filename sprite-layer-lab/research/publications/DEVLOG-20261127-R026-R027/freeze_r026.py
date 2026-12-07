"""Archive reviewed R026 sources; combined-stage diary still pending R027."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
R=APP/"evidence/experiments/R026"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not (R/"checkpoints/C001").exists()
    files_to_review=["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","REPRODUCE.md","checks/geometry-report.json","contracts/hold-close-receipt.json","presentation.py"]
    review={"id":"R026-ASTRA-SOURCE-FINAL","status":"SOURCE_FREEZE_APPROVED_LABEL_CORRECTION_CLOSED",
        "source":"Actual existing /root/astra_art_review final source response, root transcription",
        "findings":"2calls/2raw,2source scaleFAIL,2handUNKNOWN,2line-flat-cel finish supported;7lengthFAIL/1proxyPASS; no formal mask/art/animation",
        "label_correction":"Source/catalog contracts v2 label changed to actual execution contractv1; prior entries/code retained; no image or measurement rerun",
        "reviewed_hashes":[{"path":p,"sha256":sha(R/p)} for p in files_to_review],
        "journal":"Group with R027 source policy results; no new post yet","owner_acceptance":"NOT_REVIEWED"}
    save(R/"reviews/astra-final-review.json",review)
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R026-S06-ARCHIVE-TRIAL","round_id":"R026","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP","stage":"archive","archive_scope":"TRIAL","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze rejected task-directive pair, stop opening-sentence tuning","reason":"Reviewed source/math, label correction closed; R027 grouping preparation separate and no paid call",
        "inputs":["evidence/experiments/R026/reviews/astra-final-review.json"],"outputs":["evidence/experiments/R026/outcome.json","evidence/experiments/R026/WORKFLOW.md","evidence/experiments/R026/contracts/hold-final-state.json"],
        "checks":[{"name":"source_scale","verdict":"FAIL","value":"0/2"},{"name":"owner_acceptance","verdict":"NOT_RUN"}]})
    retained=sorted(p for p in R.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(R).parts and "__pycache__" not in p.parts)
    cp=R/"checkpoints/C001";cp.mkdir(parents=True)
    inventory={"id":"R026-C001","status":"LOCAL_FROZEN_REJECTED_SOURCE_TRIAL","created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(R).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in retained],"image_calls":2,"retained_raw_sources":2,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED","corrections":"Append amendment, never rewrite frozen evidence"}
    save(cp/"inventory.json",inventory)
    for item in inventory["files"]:assert sha(R/item["path"])==item["sha256"]
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text(encoding="utf-8").splitlines()[-1])["event_id"]=="EV-057"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-058","recorded_at_utc":datetime.now(timezone.utc).isoformat(),"type":"R026_TASK_DIRECTIVE_REJECTED","method_after":"0.21","image_calls":2,"raw_images":2,"source_geometry_pass":0,"source_geometry_fail":2,"hand_unknown":2,"new_final_frames":0,"record":"evidence/experiments/R026/outcome.json","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False)+"\n")
    (BASE/"checks").mkdir(exist_ok=True)
    save(BASE/"checks/R026-archive.json",{"status":"PASS","files_checked":len(retained),"inventory_sha256":sha(cp/"inventory.json"),"new_final_frames":0})
    print(json.dumps({"status":"FROZEN","files":len(retained),"inventory_sha256":sha(cp/"inventory.json")}))


if __name__=="__main__":main()
