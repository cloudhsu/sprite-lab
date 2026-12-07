"""Freeze the actual supported weapon proxy source and unresolved control."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not (BASE/"checkpoints/C001").exists()
    assert read(BASE/"checks/final-unit.json")["exit_code"]==0
    assert "Ran 85 tests" in (BASE/"checks/final-unit.stderr.log").read_text("utf-8")
    assert read(BASE/"checks/viewer-browser.json")["status"]=="PASS"
    assert read(BASE/"checks/preservation.json")["prior_TXT_PNG_byte_hash_equal"]==273
    replay=next((BASE/"checks/replay").glob("*/replay.json"));assert len(read(replay)["exact_outputs"])==9
    assert sha(APP/"METHOD.md")=="95b1c9a73f094d1d4039baddd56d5915be84c6656fa3dfc6d18cd52ddd56c960"
    assert sha(BASE/"inputs/METHOD-used.snapshot.md")=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
    for n in ["WORKFLOW.md","ASSESSMENT.md"]:
        text=(BASE/n).read_text("utf-8");assert "四項路徑解析測試" in text and "四項負測" not in text and "四項標準負測" not in text
    report=read(BASE/"checks/geometry-report.json")
    assert report["groups"]["A"]["scale_verdict"]=="UNKNOWN_SOURCE_SCALE"
    assert report["groups"]["B"]["technical_support_excluding_trial_permission"]
    save(BASE/"checks/test-wording-correction.json",{"status":"PRECISION_CORRECTION_CLOSED","source":"Actual existing Astra final source review condition",
        "old_files":"history/before-test-description-precision","replacements":{"WORKFLOW.md":["四項負測","四項路徑解析測試"],"ASSESSMENT.md":["四項標準負測","四項路徑解析測試"]},
        "meaning":"Four unittest methods: one valid-path case and three reject-condition methods","generation_or_geometry_changed":False})
    reviewed=["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","REPRODUCE.md","checks/geometry-report.json","checks/alpha-sample-contribution.json",
        "checks/A-full-artifact-path.json","checks/B-full-artifact-path.json","checks/preflight-authority-evolution.json","inputs/METHOD-used.snapshot.md","presentation.py"]
    save(BASE/"reviews/astra-final-review.json",{"id":"R029-ASTRA-SOURCE-FINAL","status":"SOURCE_AND_METHOD_FREEZE_APPROVED_PRECISION_CORRECTION_CLOSED",
        "source":"Actual existing /root/astra_art_review final source/METHOD0.23 approval, root transcription; literal wording correction verified by root",
        "findings":"2calls/2raw;A unknown, B necessary weapon proxy geometry supported;3applicablelengthPASS/1UNKNOWN/4NA;0contact/character/animation/owneracceptance",
        "reviewed_files":[{"path":n,"sha256":sha(BASE/n)} for n in reviewed],"method_after_sha256":sha(APP/"METHOD.md"),"method_used":"0.22","method_after":"0.23",
        "closed_findings":["Four path parsing tests, not four negative tests","Diagram minimum1px display explicit, numerical radius unchanged"],
        "alpha_scope":"B reviewed backgrounds and regions only; two pixels max1channel contribution does not certify all edges",
        "source_selection":"Retain exact B raw/mapping for further source/assembly tests; framing not general production default","owner_acceptance":"NOT_REVIEWED"})
    save(BASE/"checks/final-validation.json",{"status":"PASS_SCOPED_SOURCE_AND_TRACEABILITY","standard_unit_tests":85,"exact_stored_source_replay_outputs":9,
        "full_actual_output_hint_path_receipts":2,"new_source_entries":2,"inspections_each":9,"prior_catalog_versions_equal":82,"old_baseline_hashes_equal":64,
        "prior_public_files_equal":273,"additional_root_TXT_equal":1,"old_frozen_rounds_checked":12,
        "source_geometry_proxy_support":1,"source_unknown":1,"new_final_frames":0,"owner_acceptance":"NOT_REVIEWED",
        "not_claimed":["General framing success rate","New full character or8direction validation","Independent AI and program observations","Hand identity or contact from a sword-only source"]})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R029-S07-METHOD-023","round_id":"R029","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"PASS",
        "operation":"Adopt source provenance and observation interpretation rules in METHOD0.23","reason":"One weapon proxy source supported, framing still experimental; preserve used0.22 authority bytes",
        "inputs":["evidence/experiments/R029/reviews/astra-final-review.json"],"outputs":["METHOD.md","evidence/experiments/R029/checks/preflight-authority-evolution.json"],
        "checks":[{"name":"final_art_acceptance","verdict":"NOT_RUN","value":0}]})
    record_event(APP,{"event_id":"R029-S08-ARCHIVE-TRIAL","round_id":"R029","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"CLIP","stage":"archive","archive_scope":"TRIAL","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze one weapon proxy-supported source and one unresolved control","reason":"Source review, fixed inverse, complete path proof,9output replay and prior-data checks complete; journal outside frozen experiment",
        "inputs":["evidence/experiments/R029/reviews/astra-final-review.json"],"outputs":["evidence/experiments/R029/outcome.json","evidence/experiments/R029/checks/final-validation.json"],
        "checks":[{"name":"new_final_frames","verdict":"NOT_RUN","value":0},{"name":"source_proxy_supported","verdict":"PASS","value":1}]})
    files=sorted(p for p in BASE.rglob("*") if p.is_file() and "checkpoints" not in p.relative_to(BASE).parts and "__pycache__" not in p.parts)
    cp=BASE/"checkpoints/C001";cp.mkdir(parents=True)
    save(cp/"inventory.json",{"id":"R029-C001","status":"FROZEN_ONE_WEAPON_PROXY_SUPPORTED_PENDING_FOLLOWUP","created_at_utc":datetime.now(timezone.utc).isoformat(),
        "files":[{"path":p.relative_to(BASE).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],"image_calls":2,"raw_images":2,
        "source_proxy_supported":1,"source_unknown":1,"new_final_frames":0,"new_posts_in_experiment":0,"method_used":"0.22","method_after":"0.23","owner_acceptance":"NOT_REVIEWED",
        "corrections":"Append amendment; never rewrite frozen source or inventory"})
    for item in read(cp/"inventory.json")["files"]:assert sha(BASE/item["path"])==item["sha256"]
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text("utf-8").splitlines()[-1])["event_id"]=="EV-061"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-062","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"R029_FIXED_WEAPON_VIEWPORT_PROXY_SUPPORTED","method_used":"0.22","method_after":"0.23","image_calls":2,"raw_images":2,"source_proxy_supported":1,"source_unknown":1,
        "new_final_frames":0,"record":"evidence/experiments/R029/outcome.json","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False)+"\n")
    print(json.dumps({"status":"FROZEN","files":len(files),"inventory_sha256":sha(cp/"inventory.json"),"source_proxy_supported":1,"new_final_frames":0}))


if __name__=="__main__":main()
