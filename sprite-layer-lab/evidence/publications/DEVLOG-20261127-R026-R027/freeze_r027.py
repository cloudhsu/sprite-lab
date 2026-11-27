"""Freeze reviewed rejected source groups; owner art acceptance stays separate."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
R=APP/"evidence/experiments/R027"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not (R/"checkpoints/C001").exists()
    names=["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","REPRODUCE.md","check_assembly_eligibility.py",
        "checks/source-geometry-report.json","checks/assembly-eligibility.json","checks/role-label-correction.json","contracts/hold-close-receipt.json"]
    save(R/"reviews/astra-final-review.json",{"id":"R027-ASTRA-SOURCE-FINAL","status":"SOURCE_FREEZE_APPROVED_ROLE_LABEL_CORRECTION_CLOSED",
        "source":"Actual existing /root/astra_art_review source-stage and METHOD0.22 response, root transcription",
        "findings":"3calls/3raw,2source groups at1vs2call, both rejected;3lengthFAIL/2UNKNOWN/2proxyPASS/5NA;RIGHT-supported1/handUNKNOWN1/weaponNA1",
        "correction":"Optional observed grasp axis is an ARM_HAND-only field; FULL/WEAPON default label nowNOT_APPLICABLE_ROLE; old code/report retained; all numbers and decisions unchanged",
        "reviewed_files":[{"path":n,"sha256":sha(R/n)} for n in names],"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED"})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R027-S07-ARCHIVE-TRIAL","round_id":"R027","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP",
        "stage":"archive","archive_scope":"TRIAL","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze rejected whole versus split source policies with role-aware checks","reason":"Actual source review and role-label correction closed; pending publication checks outside frozen trial",
        "inputs":["evidence/experiments/R027/reviews/astra-final-review.json"],
        "outputs":["evidence/experiments/R027/outcome.json","evidence/experiments/R027/WORKFLOW.md","evidence/experiments/R027/contracts/hold-final-state.json"],
        "checks":[{"name":"adopted_source_groups","verdict":"FAIL","value":"0/2"},{"name":"owner_acceptance","verdict":"NOT_RUN"}]})
    files=sorted(p for p in R.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(R).parts and "__pycache__" not in p.parts)
    cp=R/"checkpoints/C001";cp.mkdir(parents=True)
    save(cp/"inventory.json",{"id":"R027-C001","status":"LOCAL_FROZEN_REJECTED_SOURCE_GROUP_TRIAL","created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(R).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],
        "image_calls":3,"retained_raw_sources":3,"candidate_source_groups":2,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED","corrections":"Append amendment; never rewrite frozen evidence"})
    for item in json.loads((cp/"inventory.json").read_text("utf-8"))["files"]:assert sha(R/item["path"])==item["sha256"]
    method=sha(APP/"METHOD.md");assert method=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text("utf-8").splitlines()[-1])["event_id"]=="EV-058"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-059","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"R027_SOURCE_GROUP_POLICY_REJECTED_ROLE_CHECKS_ADOPTED","method_used":"0.21","method_after":"0.22","method_sha256":method,
        "image_calls":3,"raw_images":3,"source_groups":2,"adopted_groups":0,"new_final_frames":0,"record":"evidence/experiments/R027/outcome.json","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False)+"\n")
    save(BASE/"checks/R027-archive.json",{"status":"PASS","files_checked":len(files),"inventory_sha256":sha(cp/"inventory.json"),"new_final_frames":0})
    print(json.dumps({"status":"FROZEN","files":len(files),"inventory_sha256":sha(cp/"inventory.json")}))


if __name__=="__main__":main()
