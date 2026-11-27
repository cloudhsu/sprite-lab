"""Preserve initial L039 draft, correct reference scope and label R026 panel."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    meta=APP/"evidence/publications/LAYER-SERIES/posts/L039/post.json"
    story=read(meta);folder=APP/story["folder"];txt=folder/"發文內容.txt"
    history=BASE/"history/before-precision-review";history.mkdir(parents=True)
    for path,name in [(meta,"post.json"),(BASE/"stories.json","stories.json"),(txt,"發文內容.txt"),(BASE/"render.html","render.html")]:
        (history/name).write_bytes(path.read_bytes())
    old="這次也依部件分配參考：臂手看握持，劍只看同一來源的金屬材質片，所以結果只能比較這兩套做法，不能說差異全是圖層數造成。"
    new="第三張參考按部件分配：臂手看完整握持圖，劍只取同圖的護手與柄尾材質；兩者的位置與大小依各自的 3D 導引，另有共用材質和灰身體參考。所以結果只能比較這兩套做法，不能說差異全是圖層數造成。"
    assert old in story["facebook"]
    story["facebook"]=story["facebook"].replace(old,new)
    text=txt.read_text("utf-8-sig");assert old in text;txt.write_bytes(b"\xef\xbb\xbf"+text.replace(old,new).encode())
    story["problem_evidence_caption"]="拆件前的 R026：中間依圖生成，右邊原位材質重繪。兩張都未採用。"
    for path,value in [(meta,story),(BASE/"stories.json",{"id":"DEVLOG-20261127-R026-R027","series_theme":story["series_theme"],"stories":[story]})]:
        path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())
    oldsha="2bcd570205571787f3acac95b7ff0f0caa97eed352cc4b3997d80edebabcb372"
    original=BASE.parent/"shared-renderers"/(oldsha+".js");assert sha(original)==oldsha
    code=original.read_text("utf-8")
    needle="refs[0].kind==='GEOMETRY_GUIDE'?'保留的三維導引／非人物成品':'保留的實際開發試作'"
    assert code.count(needle)==1
    code=code.replace(needle,"story.problem_evidence_caption||("+needle+")")
    digest=hashlib.sha256(code.encode()).hexdigest();dest=original.with_name(digest+".js");assert not dest.exists();dest.write_bytes(code.encode())
    html=BASE/"render.html";s=html.read_text("utf-8");assert oldsha in s;html.write_bytes(s.replace(oldsha,digest).encode())
    (BASE/"reviews/astra-initial-copy-six-cards.json").write_text(json.dumps({"status":"AI_REVIEWED_TWO_CORRECTIONS_REQUESTED",
        "source":"Actual existing /root/astra_art_review response, root transcription","source_hashes_checked":21,"six_actual_cards_reviewed":True,
        "corrections":["FB third-reference scope versus whole tool packet","Card2 explicit R026 A/E label, not R027 A/B"],
        "method_0_22_sha256":"e4d6de44c9f78140b3eb81d9baea503895c152c7dc1b1ee82e2f836b807950da",
        "renderer":{"parent_sha256":oldsha,"new_sha256":digest,"only_change":"Optional per-story evidence caption, old default preserved","historical_renderer_changed":False},
        "state":"CORRECTIONS_APPLIED_RERENDER_AND_RECHECK_PENDING","owner_acceptance":"NOT_REVIEWED"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Review precision corrections saved; historical sources unchanged")


if __name__=="__main__":main()
