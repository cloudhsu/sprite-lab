"""Bind reviewed public draft bytes and current source evidence without publication."""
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
    assert read(BASE/"browser-diaries/preview-browser.json")["topics"]==40
    preservation=read(BASE/"checks/preservation.json");assert preservation["prior_TXT_PNG_byte_hash_equal"]==273 and len(preservation["frozen_inventories"])==13
    facts=read(BASE/"source-receipt.json");assert len(facts["sources"])==22
    for row in facts["sources"]:assert sha(ROOT/row["path"])==row["sha256"]
    assert sha(APP/"METHOD.md")=="95b1c9a73f094d1d4039baddd56d5915be84c6656fa3dfc6d18cd52ddd56c960"
    path=APP/"evidence/publications/LAYER-SERIES/posts/L040/post.json";post=read(path);folder=APP/post["folder"]
    assert post["production"]=="COMPLETE_DRAFT" and post["status"]=="draft" and post["published_platforms"]==[]
    assert len(list(folder.iterdir()))==7 and len(list(folder.glob("*.png")))==6
    story=read(BASE/"stories.json")["stories"][0]
    expected=story["facebook"]+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(story["threads"])+"\n"
    assert (folder/"發文內容.txt").read_text("utf-8-sig")==expected,"Preserve any owner edits, require review instead of overwrite"
    latest=sorted((BASE/"history").glob("before-render-*"))[-1]/"L040"
    files=sorted(folder.glob("*.png"));changed=[p.name for p in files if sha(p)!=sha(latest/p.name)]
    assert len(changed)==5 and files[-1].name not in changed
    save(BASE/"reviews/astra-final-review.json",{"id":"L040-ASTRA-FINAL","status":"AI_REVIEWED_CORRECTIONS_CLOSED",
        "source":"Actual existing /root/astra_art_review final L040 response, root transcription",
        "reviewed":"FB/Threads/all initial6PNG; final revised1-5PNG and final text;card6 byte-identical;22source hashes match",
        "closed_findings":["R028A bare rod/B explicit cap separated in FB","Card2 R028 outcome distinct from laterR029 supported source","Plain1024pixel same-canvas coordinate and display-window language"],
        "public_artifacts":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())],
        "metadata_reviewed_before_register_sha256":sha(BASE/"history/before-register/post.json"),"metadata_at_integration_sha256":sha(path),
        "fact_packet_at_review_sha256":sha(BASE/"source-receipt.json"),"method_sha256":sha(APP/"METHOD.md"),
        "source_scope":"4sourcecalls/4raw across2rounds,1scaleFAIL2UNKNOWN1proxy-supported;0newcharacter/animation/owneracceptance",
        "decision":"CAN_INTEGRATE_COMMIT_AS_DRAFT","owner_acceptance":"NOT_REVIEWED","external_publication":"NOT_PERFORMED"})
    history=BASE/"history/final-review-projection";history.mkdir(parents=True)
    for p,name in [(path,"post-at-integration.json"),(BASE/"source-receipt.json","source-receipt-at-review.json")]: (history/name).write_bytes(p.read_bytes())
    post["independent_review"]="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED";post["review_record"]=(BASE/"reviews/astra-final-review.json").relative_to(APP).as_posix()
    path.write_bytes((json.dumps(post,ensure_ascii=False,indent=2)+"\n").encode())
    facts["status"]="DRAFT_AI_REVIEWED_TECHNICALLY_VERIFIED";facts["review"]=post["review_record"];facts["review_sha256"]=sha(BASE/"reviews/astra-final-review.json")
    facts["review_status_projection_only"]="All22source hashes and public TXT/PNG unchanged from final reviewed packet"
    for p in [BASE/"source-receipt.json",path.parent/"sources.json"]:p.write_bytes((json.dumps(facts,ensure_ascii=False,indent=2)+"\n").encode())
    entry=APP/"00_START_HERE.md";(history/"entry-before-status.md").write_bytes(entry.read_bytes())
    s=entry.read_text("utf-8");assert "L040日誌" in s and "草稿製作中" in s;entry.write_text(s.replace("草稿製作中","草稿",1),encoding="utf-8")
    sys.path.insert(0,str(ROOT/"tools"));from devlog_series import sync
    print(json.dumps(sync(ROOT)))
    evo=APP/"evolution.jsonl";assert json.loads(evo.read_text("utf-8").splitlines()[-1])["event_id"]=="EV-062"
    with evo.open("a",encoding="utf-8") as stream:stream.write(json.dumps({"event_id":"EV-063","recorded_at_utc":datetime.now(timezone.utc).isoformat(),"type":"L040_WEAPON_SOURCE_PROXY_SUPPORT_REVIEWED_DRAFT",
        "method_after":"0.23","new_posts":1,"new_cards":6,"image_calls":0,"new_final_frames":0,"publication_state":"draft","owner_acceptance":"NOT_REVIEWED",
        "record":"evidence/publications/DEVLOG-20261128-R028-R029/source-receipt.json"},ensure_ascii=False)+"\n")


if __name__=="__main__":main()
