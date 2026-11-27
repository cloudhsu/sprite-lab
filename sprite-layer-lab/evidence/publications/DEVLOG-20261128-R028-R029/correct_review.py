"""Clarify round attribution and use plain coordinate language on the cards."""
from pathlib import Path
import hashlib
import json
import re

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    meta=APP/"evidence/publications/LAYER-SERIES/posts/L040/post.json";story=read(meta);folder=APP/story["folder"];txt=folder/"發文內容.txt"
    h=BASE/"history/before-precision-review";h.mkdir(parents=True)
    for p,name in [(meta,"post.json"),(BASE/"stories.json","stories.json"),(txt,"發文內容.txt"),(BASE/"render.html","render.html")]:
        (h/name).write_bytes(p.read_bytes())
    old="我們保留原柄尾中心，在導引上加一個明確灰帽，再做新A、B各一次。"
    new="R028的A沿用原圓柱柄底，B才在同一柄尾中心加上灰色端帽，兩組各產一張。"
    assert old in story["facebook"]
    story["facebook"]=story["facebook"].replace(old,new)
    text=txt.read_text("utf-8-sig");assert old in text;txt.write_bytes(b"\xef\xbb\xbf"+text.replace(old,new).encode())
    story["problem_remaining"]="下一輪R029才出現一張尺寸代理檢查有支持的武器來源。"
    story["change"]="同一完整武器：全畫布與近景，回原坐標用同門檻比較。"
    story["comparison_caption"]="數字是同一1024像素畫布的投影長度。兩張依事前倍率與原點換回，再取同區放大閱讀。"
    for p,value in [(meta,story),(BASE/"stories.json",{"id":"DEVLOG-20261128-R028-R029","series_theme":story["series_theme"],"stories":[story]})]:p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())
    html=BASE/"render.html";s=html.read_text("utf-8");match=re.search(r'../shared-renderers/([a-f0-9]{64})\.js',s);assert match
    parent_hash=match[1];parent=BASE.parent/"shared-renderers"/(parent_hash+".js");assert sha(parent)==parent_hash
    code=parent.read_text("utf-8");start=code.index("else if(page===2)");end=code.index("else if(page===3)",start)
    part=code[start:end];assert part.count("e(story.remaining)")==2
    modified=part.replace("e(story.remaining)","e(story.problem_remaining||story.remaining)")
    code=code[:start]+modified+code[end:];digest=hashlib.sha256(code.encode()).hexdigest();dest=parent.with_name(digest+".js");assert not dest.exists();dest.write_bytes(code.encode())
    html.write_bytes(s.replace(parent_hash,digest).encode())
    review={"status":"AI_REVIEWED_TWO_ROUND_ATTRIBUTION_CORRECTIONS","source":"Actual existing /root/astra_art_review L040 review, root transcription",
        "all_actual_six_cards_reviewed":True,"source_hashes_verified":22,
        "corrections":["FB R028A bare rod/B explicit cap, not both added cap","Card2 R028 outcome separated from laterR029 supported source"],
        "optional_readability_applied":"Plain same1024pixel canvas wording for inverse/canonical/fit",
        "renderer":{"parent_sha256":parent_hash,"new_sha256":digest,"only_change":"Optional problem_remaining field in card2, prior defaults preserved","old_renderers_edited":False},
        "state":"APPLIED_RERENDER_RECHECK_PENDING","new_image_calls":0,"owner_acceptance":"NOT_REVIEWED"}
    with (BASE/"reviews/astra-initial-six-cards.json").open("x",encoding="utf-8") as stream:json.dump(review,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print("Round attribution and plain-language captions corrected; prior copy and renderer retained")


if __name__=="__main__":main()
