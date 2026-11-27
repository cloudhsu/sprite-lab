"""Author one source-grounded L039 draft; never replace an existing post."""
from pathlib import Path
import hashlib
import json
import shutil

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    a=APP/"evidence/experiments/R026";b=APP/"evidence/experiments/R027"
    oa,ob=read(a/"outcome.json"),read(b/"outcome.json")
    assert oa["image_calls"]==2 and ob["image_calls"]==3
    assert oa["new_final_character_frames"]==ob["new_final_character_frames"]==0
    series=read(APP/"devlogs/series.json")
    assert max(int(e["post_id"][1:]) for e in series["entries"])==38
    title="手和劍分開畫，組起來就會比較準嗎"
    folder=APP/"devlogs"/("L039_"+title);metadata=APP/"evidence/publications/LAYER-SERIES/posts/L039"
    assert not folder.exists() and not metadata.exists(),"Preserve existing owner text and pictures"
    folder.mkdir();metadata.mkdir()
    for n in ["assets","checks","reviews"]:(BASE/n).mkdir(exist_ok=True)
    for source,name in [(b/"previews/guide-and-source-roles.png","all-source-roles.png"),
        (b/"previews/actual-source-group-guides.png","actual-guides.png"),
        (b/"previews/ARM_HAND-source-canonical-window.png","arm-source.png"),
        (b/"previews/WEAPON-source-canonical-window.png","weapon-source.png"),
        (a/"previews/guide-A-E-same-canonical-window.png","task-directive-pair.png")]:
        shutil.copyfile(source,BASE/"assets"/name)
    theme=series["theme"];heading="【"+theme+"】"
    facebook=heading+"\n\n"+title+"\n\n"+"""前面一直用完整的手臂、手掌和劍一起產圖，比例常常跑掉。這次我想試試，把劍當成獨立部件，會不會比較好控制？

正式拆之前，先用兩張新圖比較任務說法。參考完全一樣，一張要求依圖生成，一張要求沿原位置做材質重繪。這一對裡，後者四段長度都比較接近導引，但仍有三段超出容差，手別也無法確認。比較接近，還不能直接拿去組。

接著固定同一個東南方向、舉劍過頭的動作格，做兩種分組。A 把手臂、手掌、整把劍一起生成，花一次；B 保留手臂和手掌連在一起，整把劍另外生成，花兩次。這次也依部件分配參考：臂手看握持，劍只看同一來源的金屬材質片，所以結果只能比較這兩套做法，不能說差異全是圖層數造成。

這裡的分層，要保留完整部件。Codex 從同一份 3D 模型，分別渲染臂手和整把劍；原本被手擋住的柄段也在。不能從可見的武器區域直接剪一張，否則要貼進手裡時，背後那一段早就不見了。

回圖交給 Astra 看原生尺寸，再按事前固定的畫布座標量測。拆開的臂手，拇指和指序有足夠證據支持是右手；可是上臂長度約 123.65，導引只有 49.55，仍明顯過長。劍的刃長約 186.37，接近導引 186.21；劍柄卻是 56.65，超過導引 39.90。這些都是共同畫布上的投影值，不是人的實際骨長。

所以兩套來源組都沒有進合成。這時把劍移進拳頭，或把整條手臂縮小，看起來也許比較順，卻會把來源本身的比例問題藏起來。這輪先把原圖留下，沒有做輸出遮罩或人物組合。

檢查也得隨部件改變。單獨的劍沒有左右手問題，應記不適用；只有臂手的來源，還沒有劍的端點，不能直接拿來量肘到劍柄握點。拳內握軸看不清，就記未知，不能拿掌中心補上。右手形態獲支持，也還不代表這隻手已經握住另一張圖的劍。

另外找到一個值得追的線索：原本 3D 握柄只有圓柱，沒有獨立的尾端金屬帽。回圖是不是把原柄底當成加裝端帽的起點？目前只是推測，舊的失敗判定保留。下一輪會固定原柄尾中心，只比較導引有沒有明確畫出端帽。

兩輪合計 5 次產圖、5 張原圖，四個來源組都未採用，沒有新人物或動畫。這次的收穫是拆清楚了：手別較容易判讀、劍刃長度接近，與整套來源可以正確組合，是不同的事情。每組只有一次，也還不能推成普遍成功率。"""+"\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads=["1/3 "+heading+"\n\n"+title+"\n\n固定同一個東南方向舉劍格：A完整臂手劍一起畫，花1次；B連續臂手和完整劍分開畫，花2次。部件參考也依用途分配，這是兩套製作做法的比較，不能把差異全歸給圖層數。導引從同一3D模型各自完整渲染，被手擋住的柄段也保留。",
        "2/3 拆開的臂手，右手形態獲Astra支持，但上臂投影123.65，導引49.55，仍太長。劍刃186.37接近導引186.21，劍柄卻56.65、導引39.90。兩套來源組都沒進合成；不把劍移進拳頭來藏比例問題。單獨武器的手別是不適用，拳內握軸看不清則是未知，兩者分開記。",
        "3/3 加上前一輪任務語句比較，合計5次產圖、5原圖，四個來源組都未採用，0新人物／動畫。右手形態有支持，不等於已握住另一張劍。另發現3D柄沒有獨立端帽，下一輪只測明確畫出端帽是否有幫助；目前是待測推測，不改舊FAIL。每組一次，不能推普遍成功率。 #精靈圖"]
    assert all(len(t)<=420 for t in threads)
    text=facebook+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(threads)+"\n"
    (folder/"發文內容.txt").write_bytes(b"\xef\xbb\xbf"+text.encode())
    asset=lambda name,kind="REAL_EXPERIMENT_FIXED_CANONICAL_DISPLAY":{"path":(BASE/"assets"/name).relative_to(APP).as_posix(),"kind":kind}
    story={"number":39,"post_id":"L039","lab_id":"layer","series_theme":theme,"title":title,"folder":folder.relative_to(APP).as_posix(),
        "facebook":facebook,"threads":threads,"status":"draft","production":"COPY_READY_IMAGES_PENDING","published_platforms":[],"images":[],"concept":"layers",
        "source_job":BASE.relative_to(APP).as_posix(),"publication_authority":"evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem":"完整臂手劍比例難控制，拆成兩份來源會不會較容易？",
        "change":"A完整臂手劍1call；B連續臂手＋完整劍2call，依部件路由相關參考。",
        "remaining":"兩個來源組都未採用；沒有輸出mask、診斷合成或新人物動畫。",
        "steps":[["同一模型，各自保留完整部件","手後柄段也渲染；不裁可見ID。輸入保留300個原被臂手遮住的武器像素。"],
            ["來源先檢查，再決定能否組合","原生標點，按固定畫布換算；不依回圖bbox縮放，也不移劍套拳。"],
            ["按角色分清不適用與未知","劍沒有手別；臂手還沒有武器端點。實際接觸仍待組合後檢查。"]],
        "lesson":["右手形態有支持，比例還要另查。","刃長接近，不代表整把劍合格。","拆件增加呼叫成本，成功率要靠後續實測。"],
        "evidence":[asset("task-directive-pair.png")],"cover_evidence":asset("all-source-roles.png"),
        "cover_caption":"三列是完整、臂手、武器的實際導引與AI來源；分開展示，沒有組合成品",
        "cover_kind":"真實對照／兩種來源分組、3次產圖，均未採用",
        "pair_evidence":[asset("arm-source.png"),asset("weapon-source.png")],
        "pair_labels":["臂手／右手有支持，上臂過長","完整劍／刃長接近，柄長失敗"],
        "comparison_caption":"兩張同為B組的分開來源，非合成。單位是共同1024畫布的投影代理；沒有按輪廓fit。",
        "flow_evidence":asset("actual-guides.png","ACTUAL_3D_COMPONENT_GUIDES"),
        "flow_caption":"同mesh的完整導引；3D只作定位／比較，沒有貼入正式成果。",
        "result_rows":[["本輪R027成本","A 1call對B 2call；2來源組均退回。"],
            ["來源檢查","3張尺度FAIL；手別：右手支持1、未知1、武器不適用1。"],
            ["兩輪合計","R026＋R027：5call／5raw，四個來源組均未採用。"],
            ["下一步／未執行","測明確端帽導引；0新人物／動畫，使用者未接受。"]]}
    save(metadata/"post.json",story);save(BASE/"stories.json",{"id":"DEVLOG-20261127-R026-R027","series_theme":theme,"stories":[story]})
    sources=[a/n for n in ["outcome.json","WORKFLOW.md","checks/geometry-report.json","checkpoints/C001/inventory.json"]]
    sources += [b/n for n in ["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","contracts/trial-v1.json","checks/guide-render-report.json","checks/source-geometry-report.json","checks/assembly-eligibility.json"]]
    for role,job in read(b/"contracts/trial-v1.json")["job_ids"].items():
        sources += [b/"reviews"/f"astra-{role}-observations.json",b/"attempts"/job/"raw.png",b/"attempts"/job/"selected-execution-evidence.json"]
    facts={"id":"L039-FACTS","status":"DRAFT_PENDING_INDEPENDENT_REVIEW","sources":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sources],
        "audience":"研究分圖層2D精靈的開發者","promise":"分組、手別、比例與真正接觸要分開看","voice_basis":"使用者指定沿用的layer日誌格式及既有稿件，無額外個人寫作檢索",
        "observed":{"image_calls_R026":2,"image_calls_R027":3,"raw_images_total":5,"source_groups_total":4,"adopted_groups":0,"new_final_frames":0,"new_animations":0,"owner_accepted":0},
        "roles":{"Codex":"contracts/prompts/complete guide/code/measurements/layout/draft","Luna":"same existing role, five calls across two rounds","Astra":"same existing reviewer, input/source/math and pending copy/six-card review"},
        "limits":ob["limits"],"future_not_run":ob["next_hypothesis"],"publication":"DRAFT; no external publishing"}
    save(BASE/"source-receipt.json",facts);save(metadata/"sources.json",facts)
    previous=APP/"evidence/publications/DEVLOG-20261127-R025"
    shutil.copyfile(previous/"render.html",BASE/"render.html")
    code=(previous/"render-cards.mjs").read_text(encoding="utf-8").replace("DEVLOG-20261127-R025","DEVLOG-20261127-R026-R027")
    with (BASE/"render-cards.mjs").open("x",encoding="utf-8") as stream:stream.write(code)
    print("L039 authored as draft; six real-evidence cards pending")


if __name__=="__main__":main()
