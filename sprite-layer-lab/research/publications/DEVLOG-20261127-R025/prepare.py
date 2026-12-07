"""One L038 draft on fixed inverse comparison and real unknown observations."""
from pathlib import Path
import hashlib
import json
import shutil

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
R=APP/"evidence/experiments/R025"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    outcome=read(R/"outcome.json")
    assert outcome["image_calls"]==outcome["source_geometry_fail"]==outcome["AI_hand_unknown"]==2
    assert outcome["AI_RIGHT_supported"]==outcome["new_final_character_frames"]==outcome["owner_accepted"]==0
    series=read(APP/"devlogs/series.json");assert max(int(e["post_id"][1:]) for e in series["entries"])==37
    title="放大導引後，怎麼公平比較回圖"
    folder=APP/"devlogs"/("L038_"+title);metadata=APP/"evidence/publications/LAYER-SERIES/posts/L038"
    assert not folder.exists() and not metadata.exists(),"One-time authoring, preserve owner copy"
    folder.mkdir();metadata.mkdir()
    for name in ["assets","checks","reviews"]:(BASE/name).mkdir(exist_ok=True)
    for source,name in [(R/"previews/guide-A-V-same-canonical-window.png","canonical-pair.png"),
        (R/"previews/A-source-canonical-window.png","A-canonical.png"),(R/"previews/V-source-canonical-window.png","V-canonical.png"),
        (R/"previews/actual-input-viewports.png","actual-inputs.png"),(R/"attempts/R025-SE-F03-RIGHT-V-A01/raw.png","V-native-raw.png")]:shutil.copyfile(source,BASE/"assets"/name)
    theme=series["theme"];heading="【"+theme+"】"
    facebook=heading+"\n\n"+title+"\n\n"+"""前面幾輪，完整持劍臂常常偏長。這次保留原本的部件分組，換一個小問題：如果讓導引裡的手臂占更大的畫面，回圖會不會比較貼近原姿勢？

Codex 先從既有導引選定方形視窗，確認整條手臂、整把劍和灰色身體都還在裡面。A 用完整畫布，V 把這個固定視窗放大；材質、握持參考、相機和動作格維持相同。條件交給 Astra 審完，再讓同一個 Luna 各產一次。

這裡有個比較時容易漏掉的地方：兩張回圖雖然尺寸相同，代表的原座標範圍卻不同。V 先被放大過，回來就要照事前定好的倍率與原點還原。不能看到回圖太大，才另外找個倍率縮到順眼。

還原後，V 的肘到握柄基準、劍柄和劍刃，仍都超出原容差；這三項也比本輪 A 更偏離。兩張都沒有進正式合成。這一對沒產生可用來源，每組只一次，還不能說放大導引在其他格一定有效或一定無效。

另一個收穫出現在檢查。Astra 看 V 原圖時，能找到肘彎、腕口和劍端，但袖子末端沒有足夠清楚的附著中心。於是袖根保留未知，上臂長度和對肩平移也一起未知；其他看得見的段落仍能計算。這次沒從輪廓最低點硬補一個肩點。

兩張握持都可讀，但掌背與虎口的證據不足以可靠確認右手，手別同樣記未知。提示詞寫了右手，不能直接當成回圖已經畫對。武器軸線的描述也改讀實際審查，不再由程式預填近似共線。

這輪共2次產圖、2張來源退回，沒有新人物、動畫或使用者接受。原圖、固定視窗、逆映射、估點與未知都保留。下一輪停止調視窗，只比較第一張參考的任務語句：依圖生成，或沿原位置做材質重繪，再看模型能保留多少投影。"""+"\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads=["1/3 "+heading+"\n\n"+title+"\n\n這次保留完整持劍臂，A用全畫布，V把事前固定視窗放大，交同一Luna各產一次。回圖尺寸一樣，代表的原座標範圍卻不同，要用先定好的倍率與原點還原，再比較投影長度。",
        "2/3 還原後，V三項可比長度仍超容差，且比這輪A更偏離；兩張都沒進合成。Astra在V能看到肘、腕和劍端，袖根附著中心卻不清楚，就保留未知，上臂長度與對肩平移也未知；其他已知段仍能量，不從輪廓硬補點。",
        "3/3 兩張握持可讀，手別證據仍不足，不能因prompt寫右手就算畫對。這輪2次產圖、2來源退回，沒有新動畫或使用者接受。每組一次不推普遍效果；下一輪改比依圖生成與原位材質重繪，保留所有失敗和未知。 #精靈圖"]
    assert all(len(t)<=420 for t in threads)
    text=facebook+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(threads)+"\n"
    with (folder/"發文內容.txt").open("xb") as stream:stream.write(b"\xef\xbb\xbf"+text.encode())
    asset=lambda name,kind="REAL_EXPERIMENT_FIXED_INVERSE_DISPLAY":{"path":(BASE/"assets"/name).relative_to(APP).as_posix(),"kind":kind}
    story={"number":38,"post_id":"L038","lab_id":"layer","series_theme":theme,"title":title,"folder":folder.relative_to(APP).as_posix(),
        "facebook":facebook,"threads":threads,"status":"draft","production":"COPY_READY_IMAGES_PENDING","published_platforms":[],"images":[],"concept":"layers",
        "source_job":BASE.relative_to(APP).as_posix(),"publication_authority":"evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem":"輸入視窗放大了，回圖要還原到共同座標再比較。",
        "change":"A全畫布，V固定方窗；其他參考與完整部件分組維持。",
        "remaining":"2次產圖、2來源退回；手別都未知。0新人物／動畫，每組一次不推普遍效果。",
        "steps":[["看回圖前先定視窗", "完整手劍及灰身體都保留，倍率、原點與逆映射一併凍結。"],
            ["先標原生點，再固定還原", "兩張回圖同尺寸、原座標範圍不同；不依回圖輪廓重新縮放。"],
            ["缺哪個點，就留哪項未知", "V袖根不可可靠定位，上臂與對肩平移未知；已知段繼續量。"]],
        "lesson":["共同座標的比較方式先定清楚。","看不到的點不補，已知量仍保留。","prompt寫右手，還要有回圖證據。"],
        "evidence":[asset("V-native-raw.png","REAL_NATIVE_RAW_UNEDITED")],"cover_evidence":asset("canonical-pair.png"),
        "cover_caption":"左為3D導引，中A／右V為固定逆映射後的失敗來源；非成品",
        "cover_kind":"實際來源／依事前座標還原，未依輪廓fit",
        "pair_evidence":[asset("A-canonical.png"),asset("V-canonical.png")],
        "pair_labels":["A全畫布／刃長192.2","V固定視窗／刃長269.5"],
        "comparison_caption":"數字為共同1024單位，導引刃長186.2。未按回圖bbox fit；V上臂代理仍未知。",
        "flow_evidence":asset("actual-inputs.png","ACTUAL_INPUT_GUIDE_COMPARISON"),"flow_caption":"A/V實際輸入導引，未拿回圖選視窗。",
        "result_rows":[["實際回圖","2call／2raw，無重試；兩張來源退回。"],["可觀測量","V三段長度FAIL，上臂與肩點平移UNKNOWN。"],
            ["手形與軸線","兩手別UNKNOWN；軸線依實圖審查，不預填直線。"],["正式成果","0新人物／動畫，使用者尚未檢視接受。"]]}
    save(metadata/"post.json",story);save(BASE/"stories.json",{"id":"DEVLOG-20261127-R025","series_theme":theme,"stories":[story]})
    sources=[R/n for n in ["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","contracts/trial-v2.json","checks/viewport-input-report.json","checks/geometry-report.json","reviews/astra-measure-v2.json"]]
    for g in "AV":sources += [R/"reviews"/f"astra-{g}-observations.json",R/"attempts"/f"R025-SE-F03-RIGHT-{g}-A01/raw.png",R/"attempts"/f"R025-SE-F03-RIGHT-{g}-A01/selected-execution-evidence.json"]
    facts={"id":"L038-FACTS","status":"DRAFT_PENDING_INDEPENDENT_REVIEW","sources":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sources],
        "audience":"用分圖層製作2D角色的開發者","promise":"輸入視窗處理要先定逆映射；未知依賴不補點",
        "voice_basis":"既有layer日誌與作者手改稿","observed":{"image_calls":2,"raw_images":2,"source_geometry_fail":2,"AI_hand_unknown":2,"new_final_frames":0,"new_animations":0,"owner_accepted":0},
        "roles":{"Codex":"contracts/prompts/guide viewport/code/tests/draft/six-card layout","Luna":"existing role, one raw call per group","Astra":"existing input/source review, later copy/all-six-card review"},
        "limits":outcome["limits"],"future_not_run":"Prompt-only generation vs in-place repaint instruction; separate contract/preflight","publication":"draft; no external publishing"}
    save(BASE/"source-receipt.json",facts);save(metadata/"sources.json",facts)
    previous=APP/"evidence/publications/DEVLOG-20261127-R023-R024"
    shutil.copyfile(previous/"render.html",BASE/"render.html")
    code=(previous/"render-cards.mjs").read_text(encoding="utf-8").replace("DEVLOG-20261127-R023-R024","DEVLOG-20261127-R025").replace("args.length||1","args.length||1")
    with (BASE/"render-cards.mjs").open("x",encoding="utf-8") as stream:stream.write(code)
    print("L038 source-backed draft authored; six cards pending")


if __name__=="__main__":main()
