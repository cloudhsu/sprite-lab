"""Bind actual independent review and root checks to unchanged public artifacts."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert read(BASE/"viewer-browser.json")["status"]=="PASS"
    assert read(BASE/"browser-diaries/preview-browser.json")["topics"]==37
    assert read(BASE/"checks/final-unit.json")["exit_code"]==0
    replays=list((BASE/"checks/replays").glob("*/replay.json"))
    assert replays and all(read(p)["status"]=="PASS" for p in replays)
    method_hash="f51d80641e17ae9f2260e2455f591f649a9e468b2bb2c311c2c41364ad640181"
    assert sha(APP/"METHOD.md")==method_hash
    post_path=APP/"evidence/publications/LAYER-SERIES/posts/L037/post.json"
    post=read(post_path);folder=APP/post["folder"]
    assert post["production"]=="COMPLETE_DRAFT" and len(post["images"])==6
    assert post["status"]=="draft" and post["published_platforms"]==[]
    facts=read(BASE/"source-receipt.json")
    assert len(facts["sources"])==21
    for item in facts["sources"]:assert sha(ROOT/item["path"])==item["sha256"]
    assert "只查劍刃長度" in post["threads"][0]
    assert "第一輪看完回圖才注意到刃柄比" in post["facebook"]
    assert "1024整畫布" in post["comparison_caption"]
    review={"id":"R023-R024-L037-ASTRA-FINAL","status":"AI_REVIEWED_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review final response, transcribed by root",
        "reviewer_actions":"Read-only source/code/math/method/copy and actual six PNG; card3 re-viewed after correction;21source hashes and six image hashes verified",
        "method_sha256":method_hash,"public_artifacts":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())],
        "metadata_sha256_at_review":sha(post_path),"fact_packet_sha256_at_review":sha(BASE/"source-receipt.json"),
        "closed_findings":["Threads blade wording","R023posthoc vs R024preplanned ratio explicit","1024canvas units on card3","COMPLETE_DRAFT and real six-image metadata"],
        "source_result":"All4sources rejected; no new full character/animation",
        "review_decision":"CAN_INTEGRATE_COMMIT_AS_DRAFT","owner_acceptance":"NOT_REVIEWED","external_publication":"NOT_PERFORMED"}
    save(BASE/"reviews/astra-final-review.json",review)
    history=BASE/"history/final-review-projection";history.mkdir(parents=True)
    for path,name in [(post_path,"post-at-review.json"),(BASE/"source-receipt.json","source-receipt-at-review.json")]:
        with (history/name).open("xb") as stream:stream.write(path.read_bytes())
    post["independent_review"]="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED"
    post["review_record"]=(BASE/"reviews/astra-final-review.json").relative_to(APP).as_posix()
    post_path.write_bytes((json.dumps(post,ensure_ascii=False,indent=2)+"\n").encode())
    facts["status"]="DRAFT_AI_REVIEWED_TECHNICALLY_VERIFIED"
    facts["review"]=post["review_record"];facts["review_sha256"]=sha(BASE/"reviews/astra-final-review.json")
    facts["review_status_projection_only"]="Source facts, public TXT and all six PNG unchanged from final reviewed packet"
    encoded=(json.dumps(facts,ensure_ascii=False,indent=2)+"\n").encode()
    (BASE/"source-receipt.json").write_bytes(encoded)
    (post_path.parent/"sources.json").write_bytes(encoded)
    sys.path.insert(0,str(ROOT/"tools"))
    from devlog_series import sync
    print(json.dumps(sync(ROOT)))
    evolution=APP/"evolution.jsonl"
    assert json.loads(evolution.read_text(encoding="utf-8").splitlines()[-1])["event_id"]=="EV-054"
    with evolution.open("a",encoding="utf-8") as stream:
        stream.write(json.dumps({"event_id":"EV-055","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
            "type":"R023_R024_REJECTED_SOURCES_L037_REVIEWED","method_after":"0.20","image_calls":4,"raw_images":4,
            "source_geometry_pass":0,"source_geometry_fail":4,"new_final_frames":0,"new_animations":0,
            "new_posts":1,"new_cards":6,"publication_state":"draft","owner_acceptance":"NOT_REVIEWED",
            "record":"evidence/publications/DEVLOG-20261127-R023-R024/source-receipt.json"},ensure_ascii=False)+"\n")


if __name__=="__main__":main()
