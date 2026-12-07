"""Bind actual final reviewer evidence and root validation to L038 draft."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert read(BASE/"viewer-browser.json")["status"]=="PASS"
    assert read(BASE/"browser-diaries/preview-browser.json")["topics"]==38
    assert read(BASE/"checks/final-unit.json")["exit_code"]==0
    assert read(BASE/"checks/preservation.json")["prior_TXT_PNG_byte_hash_equal"]==259
    assert all(read(p)["status"]=="PASS" for p in (BASE/"checks/replays").glob("*/replay.json"))
    method="18ca8f90b8d9f2d514a4b9920779345d1c58028d628053e22c1b9a19bd7f6992"
    assert sha(APP/"METHOD.md")==method
    path=APP/"evidence/publications/LAYER-SERIES/posts/L038/post.json";post=read(path);folder=APP/post["folder"]
    assert post["production"]=="COMPLETE_DRAFT" and len(post["images"])==6
    assert post["status"]=="draft" and post["published_platforms"]==[]
    assert "袖口與手的交界" in post["threads"][1]
    assert "兩張來源的持劍手別均未知" in post["result_rows"][2][1]
    facts=read(BASE/"source-receipt.json");assert len(facts["sources"])==14
    for item in facts["sources"]:assert sha(ROOT/item["path"])==item["sha256"]
    review={"id":"R025-L038-ASTRA-FINAL","status":"AI_REVIEWED_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review final response, root transcription",
        "reviewer_actions":"Read FB/Threads, all six actual PNG, all14source hashes, method0.21; final TXT/card5 precision recheck and six image hashes",
        "method_sha256":method,"public_artifacts":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())],
        "metadata_sha256_at_review":sha(path),"fact_packet_sha256_at_review":sha(BASE/"source-receipt.json"),
        "closed_findings":["Visible sleeve/hand boundary separated from anatomical wrist","Two source-image hand identities, not two hands on same character","Display crop excluded from measurement"],
        "source_result":"2sourceFAIL, both handUNKNOWN, Vattachment/upperarm/translationnull;0newfinalframes",
        "decision":"CAN_INTEGRATE_COMMIT_AS_DRAFT","owner_acceptance":"NOT_REVIEWED","external_publication":"NOT_PERFORMED"}
    save(BASE/"reviews/astra-final-review.json",review)
    history=BASE/"history/final-review-projection";history.mkdir(parents=True)
    for source,name in [(path,"post-at-review.json"),(BASE/"source-receipt.json","source-receipt-at-review.json")]:
        with (history/name).open("xb") as stream:stream.write(source.read_bytes())
    post["independent_review"]="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED"
    post["review_record"]=(BASE/"reviews/astra-final-review.json").relative_to(APP).as_posix()
    path.write_bytes((json.dumps(post,ensure_ascii=False,indent=2)+"\n").encode())
    facts["status"]="DRAFT_AI_REVIEWED_TECHNICALLY_VERIFIED";facts["review"]=post["review_record"];facts["review_sha256"]=sha(BASE/"reviews/astra-final-review.json")
    facts["review_status_projection_only"]="Source facts, public TXT and six PNG unchanged from final reviewed packet"
    for target in [BASE/"source-receipt.json",path.parent/"sources.json"]:target.write_bytes((json.dumps(facts,ensure_ascii=False,indent=2)+"\n").encode())
    sys.path.insert(0,str(ROOT/"tools"));from devlog_series import sync
    print(json.dumps(sync(ROOT)))
    evolution=APP/"evolution.jsonl";assert json.loads(evolution.read_text(encoding="utf-8").splitlines()[-1])["event_id"]=="EV-056"
    with evolution.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-057","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"L038_FIXED_INVERSE_AND_UNKNOWNS_REVIEWED","method_after":"0.21","new_posts":1,"new_cards":6,"image_calls":0,"new_final_frames":0,
        "publication_state":"draft","owner_acceptance":"NOT_REVIEWED","record":"evidence/publications/DEVLOG-20261127-R025/source-receipt.json"},ensure_ascii=False)+"\n")


if __name__=="__main__":main()
