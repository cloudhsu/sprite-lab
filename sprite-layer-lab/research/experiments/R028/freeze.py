"""Freeze source evidence after actual reviewer corrections and root checks."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not (BASE/"checkpoints/C001").exists()
    assert read(BASE/"checks/preflight-unit.json")["exit_code"]==0
    assert read(BASE/"checks/viewer-browser.json")["status"]=="PASS"
    assert read(BASE/"checks/preservation.json")["prior_TXT_PNG_byte_hash_equal"]==273
    replays=sorted((BASE/"checks/replay").glob("*/replay.json"));assert len(replays)==2
    assert all(read(p)["status"]=="PASS" and len(read(p)["exact_outputs"])==9 for p in replays)
    assert sha(BASE/"checks/geometry-report.json")=="23ba4dc4ce5f6ef6f08da3a3a619fc5130cf2cb373ebea4fbc0401363199dd55"
    assert sha(APP/"METHOD.md")=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
    outcome=read(BASE/"outcome.json");assert outcome["image_calls"]==2 and outcome["source_scale_fail"]==outcome["source_scale_unknown"]==1
    files=["WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","REPRODUCE.md","outcome.json","presentation.py","checks/geometry-report.json",
        "checks/overlay-label-correction.json","previews/A-actual-points-canonical.png","previews/B-actual-points-canonical.png"]
    save(BASE/"reviews/astra-final-review.json",{"id":"R028-ASTRA-SOURCE-FINAL","status":"SOURCE_FREEZE_APPROVED_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review source and final corrected-diagram readback, root transcription",
        "source_result":"2calls/2raw;A known source scaleFAIL,B source scaleUNKNOWN;hilt/center closer nominally only;0newfinal/animation",
        "closed_findings":["140changed=104newvisible+36recolored, not140added","Actual cap center/right label and seam/left label readable with leaders; no coordinate/radius/raw changes"],
        "reviewed_hashes":[{"path":n,"sha256":sha(BASE/n)} for n in files],"latest_replay_sha256":sha(replays[-1]),
        "journal":"No new standalone post, combine with next framing study if distinct topic; existing drafts unchanged",
        "owner_acceptance":"NOT_REVIEWED","new_production_policy_adopted":False})
    save(BASE/"checks/final-validation.json",{"status":"PASS_SCOPED_TECHNICAL_AND_TRACEABILITY","preflight_unit_tests":74,"latest_exact_replay_outputs":9,
        "new_source_entries_decoded":2,"inspections_each":9,"prior_catalog_versions_equal":80,"prior_baseline_frame_hashes_equal":64,
        "prior_public_post_files_equal":273,"additional_root_TXT_equal":1,"old_frozen_rounds_checked":11,
        "source_scale_result":{"A":"FAIL","B":"UNKNOWN"},"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED",
        "not_claimed":["Final art quality pass","Statistically established cap improvement","New eight-direction validation","Independent AI and program observations"]})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R028-S06-ARCHIVE-TRIAL","round_id":"R028","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP",
        "stage":"archive","archive_scope":"TRIAL","execution":"DONE","verdict":"REVIEW","operation":"Freeze cap guide pair with known failure and unresolved source kept distinct",
        "reason":"Actual call mapping, source review, diagram corrections,9output replay and old-data preservation closed; production not adopted",
        "inputs":["evidence/experiments/R028/reviews/astra-final-review.json"],
        "outputs":["evidence/experiments/R028/outcome.json","evidence/experiments/R028/checks/final-validation.json"],
        "checks":[{"name":"new_final_frames","verdict":"NOT_RUN","value":0},{"name":"source_result","verdict":"REVIEW","value":"A_FAIL_B_UNKNOWN"}]})
    files=sorted(p for p in BASE.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(BASE).parts and "__pycache__" not in p.parts)
    cp=BASE/"checkpoints/C001";cp.mkdir(parents=True)
    inventory={"id":"R028-C001","status":"FROZEN_UNADOPTED_SOURCE_GUIDE_TRIAL","created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(BASE).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],
        "image_calls":2,"raw_images":2,"source_scale_fail":1,"source_scale_unknown":1,"new_final_frames":0,"new_posts":0,"owner_acceptance":"NOT_REVIEWED",
        "corrections":"Append amendment, never rewrite frozen source files or this inventory"}
    save(cp/"inventory.json",inventory)
    for item in inventory["files"]:assert sha(BASE/item["path"])==item["sha256"]
    evo=APP/"evolution.jsonl";assert read(BASE/"outcome.json")["new_final_character_frames"]==0
    assert json.loads(evo.read_text("utf-8").splitlines()[-1])["event_id"]=="EV-060"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-061","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"R028_EXPLICIT_ENDCAP_LOCAL_IMPROVEMENT_UNRESOLVED","method_after":"0.22","image_calls":2,"raw_images":2,"source_scale_fail":1,"source_scale_unknown":1,
        "new_final_frames":0,"new_posts":0,"record":"evidence/experiments/R028/outcome.json","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False)+"\n")
    print(json.dumps({"status":"FROZEN","files":len(files),"inventory_sha256":sha(cp/"inventory.json"),"next_trial":"NOT_RUN"}))


if __name__=="__main__":main()
