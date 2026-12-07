"""Bind actual reviews and verification to the draft, without art acceptance."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert read(BASE/"checks/final-unit.json")["exit_code"]==0
    assert read(BASE/"viewer-browser.json")["status"]=="PASS"
    assert read(BASE/"browser-diaries/preview-browser.json")["topics"]==39
    assert read(BASE/"checks/preservation.json")["prior_TXT_PNG_byte_hash_equal"]==266
    assert all(read(p)["status"]=="PASS" for p in (BASE/"checks/replays").glob("*/replay.json"))
    facts=read(BASE/"source-receipt.json")
    for item in facts["sources"]:assert sha(ROOT/item["path"])==item["sha256"]
    assert len(facts["sources"])==21
    method=sha(APP/"METHOD.md");assert method=="e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da"
    path=APP/"evidence/publications/LAYER-SERIES/posts/L039/post.json";post=read(path);folder=APP/post["folder"]
    assert post["production"]=="COMPLETE_DRAFT" and post["status"]=="draft" and post["published_platforms"]==[]
    assert len(list(folder.iterdir()))==7
    card2=next(folder.glob("02_*.png"));assert sha(card2)=="7b423d1be3a9069a7c51846c53b91718228ea1679574ed29d1f4f4f03836edf7"
    save(BASE/"reviews/astra-final-review.json",{"id":"R026-R027-L039-ASTRA-FINAL","status":"AI_REVIEWED_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review final response, root transcription",
        "reviewed":"FB/Threads and all six actual PNG;21source hashes;METHOD0.22; final FB/card2 correction readback and six PNG comparison",
        "closed_findings":["Third-reference routing distinguished from full WEAPON tool inputs","Card2 explicitly R026 A/E, not R027 A/B","Optional grasp field role-inapplicable label"],
        "public_artifacts":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())],
        "metadata_sha256_at_review":sha(path),"fact_packet_sha256_at_review":sha(BASE/"source-receipt.json"),"method_sha256":method,
        "result":"5calls/5raw across R026+R027,4source groups all rejected,0newfinal/animation; no source grouping policy adopted",
        "decision":"CAN_INTEGRATE_COMMIT_AS_DRAFT","owner_acceptance":"NOT_REVIEWED","external_publication":"NOT_PERFORMED"})
    history=BASE/"history/final-review-projection";history.mkdir(parents=True)
    for source,name in [(path,"post-at-review.json"),(BASE/"source-receipt.json","source-receipt-at-review.json")]:
        (history/name).write_bytes(source.read_bytes())
    post["independent_review"]="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED"
    post["review_record"]=(BASE/"reviews/astra-final-review.json").relative_to(APP).as_posix()
    path.write_bytes((json.dumps(post,ensure_ascii=False,indent=2)+"\n").encode())
    facts["status"]="DRAFT_AI_REVIEWED_TECHNICALLY_VERIFIED";facts["review"]=post["review_record"];facts["review_sha256"]=sha(BASE/"reviews/astra-final-review.json")
    facts["review_status_projection_only"]="All21source hashes and public TXT/PNG unchanged from final reviewed packet"
    for target in [BASE/"source-receipt.json",path.parent/"sources.json"]:target.write_bytes((json.dumps(facts,ensure_ascii=False,indent=2)+"\n").encode())
    sys.path.insert(0,str(ROOT/"tools"));from devlog_series import sync
    print(json.dumps(sync(ROOT)))
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text("utf-8").splitlines()[-1])["event_id"]=="EV-059"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-060","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"L039_WHOLE_VERSUS_SPLIT_SOURCE_POLICIES_REVIEWED","method_after":"0.22","new_posts":1,"new_cards":6,"image_calls":0,"new_final_frames":0,
        "publication_state":"draft","owner_acceptance":"NOT_REVIEWED","record":"evidence/publications/DEVLOG-20261127-R026-R027/source-receipt.json"},ensure_ascii=False)+"\n")


if __name__=="__main__":main()
