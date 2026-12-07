"""Freeze reviewed source evidence after status corrections; no new art adoption."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
R=APP/"evidence/experiments/R025"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not (R/"checkpoints/C001").exists()
    outcome=read(R/"outcome.json")
    assert outcome["image_calls"]==outcome["source_geometry_fail"]==outcome["AI_hand_unknown"]==2
    assert outcome["new_final_character_frames"]==outcome["new_animations"]==0
    reviewed=["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","REPRODUCE.md","measure_geometry_v2.py","presentation.py",
        "checks/geometry-report.json","reviews/astra-A-observations.json","reviews/astra-V-observations.json","contracts/hold-close-receipt.json"]
    save(R/"reviews/astra-final-review.json",{"id":"R025-ASTRA-SOURCE-FINAL","status":"SOURCE_FREEZE_APPROVED_STATUS_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review final source approval plus L038/METHOD0.21 review; root transcription",
        "findings":"2calls/2raw rejected;6lengthFAIL,1UNKNOWN,1proxy-only interval pass;Vattachment/translationnull; both hand identitiesUNKNOWN;0formal art",
        "corrections_applied":"WORKFLOWstep7 completed and visible sleeve/hand boundary separated from unknown anatomical wrist target; priorv4retained",
        "reviewed_files":[{"path":n,"sha256":sha(R/n)} for n in reviewed],"owner_acceptance":"NOT_REVIEWED","external_publication":"NOT_PERFORMED"})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R025-S09-ARCHIVE-TRIAL","round_id":"R025","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP","stage":"archive","archive_scope":"TRIAL","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze rejected fixed-viewport pair and null-preserving observations","reason":"Source/code/math review complete; public draft checks remain outside frozen round",
        "inputs":["evidence/experiments/R025/reviews/astra-final-review.json"],"outputs":["evidence/experiments/R025/outcome.json","evidence/experiments/R025/WORKFLOW.md","evidence/experiments/R025/contracts/hold-final-state.json"],
        "checks":[{"name":"source_scale","verdict":"FAIL","value":"0/2"},{"name":"owner_acceptance","verdict":"NOT_RUN"}]})
    files=sorted(p for p in R.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(R).parts and "__pycache__" not in p.parts)
    checkpoint=R/"checkpoints/C001";checkpoint.mkdir(parents=True)
    save(checkpoint/"inventory.json",{"id":"R025-C001","status":"LOCAL_FROZEN_REJECTED_SOURCE_TRIAL","created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(R).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],"image_calls":2,"retained_raw_sources":2,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED","corrections":"Append outside frozen files; never rewrite inventory or source evidence"})
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text(encoding="utf-8").splitlines()[-1])["event_id"]=="EV-055"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-056","recorded_at_utc":datetime.now(timezone.utc).isoformat(),"type":"R025_FIXED_VIEWPORT_REJECTED","method_used":"0.20","method_after":"0.21","image_calls":2,"raw_images":2,"source_geometry_pass":0,"source_geometry_fail":2,"hand_unknown":2,"new_final_frames":0,"record":"evidence/experiments/R025/outcome.json","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False)+"\n")
    (BASE/"checks").mkdir(exist_ok=True)
    save(BASE/"checks/R025-archive.json",{"status":"PASS","files_checked":len(files),"inventory_sha256":sha(checkpoint/"inventory.json"),"new_final_frames":0})
    print(json.dumps({"status":"FROZEN","files":len(files),"inventory_sha256":sha(checkpoint/"inventory.json")}))


if __name__=="__main__":main()
