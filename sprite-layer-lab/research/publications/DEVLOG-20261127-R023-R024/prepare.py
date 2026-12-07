"""Author one evidence-backed L037 draft; preserve previous posts and owner edits."""
from pathlib import Path
import hashlib
import json
import shutil

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    rounds = {n: APP / "evidence/experiments" / n for n in ("R023", "R024")}
    for folder in rounds.values():
        result = read(folder / "outcome.json")
        assert result["image_calls"] == result["raw_images"] == result["source_geometry_fail"] == 2
        assert result["source_geometry_pass"] == result["new_final_character_frames"] == result["owner_accepted"] == 0
    series = read(APP / "devlogs/series.json")
    assert max(int(e["post_id"][1:]) for e in series["entries"]) == 36
    title = "劍刃接近目標，整把劍就對了嗎"
    folder = APP / "devlogs" / ("L037_" + title)
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L037"
    assert not folder.exists() and not metadata.exists(), "One-time authoring; never overwrite owner copy"
    folder.mkdir()
    metadata.mkdir()
    assets = BASE / "assets"
    assets.mkdir()
    (BASE / "reviews").mkdir(exist_ok=True)
    pairs = [(rounds["R023"] / "previews/guide-A-C-same-window.png", "R023-guide-A-C.png"),
        (rounds["R023"] / "previews/A-source-same-window.png", "R023-A-source.png"),
        (rounds["R024"] / "previews/A-source-same-window.png", "R024-A-source.png"),
        (rounds["R024"] / "previews/D-source-same-window.png", "R024-D-source.png"),
        (rounds["R024"] / "previews/ref3-A-D-same-canvas.png", "R024-actual-ref3-A-D.png")]
    for source, name in pairs:
        shutil.copyfile(source, assets / name)
    theme = series["theme"]
    heading = "【" + theme + "】"
    facebook = heading + "\n\n" + title + "\n\n" + """把持劍手臂分出來生成，有個好處：身體還沒疊上去，就能先看到完整的手、手臂和整把劍。這次也因此抓到一個只看劍尖很容易漏掉的問題。

Codex 固定右下視角的舉劍格，先比較主目標裡有沒有再放同座標灰身體。兩組仍各有一張獨立身體參考，交給同一個 Luna 各產一次。回圖後，其中 A 的劍刃長度約187，導引約186，看起來很接近；可是劍柄約90，導引只有40。手臂也仍偏長，兩張都沒採用。

這些數字都先換成同一整張畫布的單位，沒有依部件大小重新縮放。完整直劍的刃和柄共用同一軸，在這個正交視角下，投影縮短會一起作用；整片平移也不會改變兩者的長度比例。這張的刃柄比約2.09，導引約4.67，不能只拿透視來解釋。這是幫忙定位問題的診斷，不是多了一份獨立證據。

接著另開一輪，固定其他輸入，只把同一張握持參考縮到一半，放回原尺寸的透明畫布。這次重新產控制組 A，再產縮小參考的 D，沒有拿上一輪較好的圖充當新控制。縮小也會少掉指部細節，底層如何處理參考則沒有揭露。

D 的四項投影長度都比這輪 A 接近導引，但 Astra 看原圖估點、保留誤差範圍後，四項仍超出事前容差。D 的柄長還是目標約2.1倍；刃柄比約2.70，也沒有回到導引的4.67。比較接近，跟已經可用，這次分開記。

兩輪共4次產圖、4張原圖，4張來源都沒有進正式合成。四張右手形態有 AI 的可見支持，實際指面接觸、腕口真值與三維可達性仍留未知；沒有新增人物格、動畫或使用者接受。

這次留下的經驗是：完整來源要在遮擋前查，刃長、柄長和手臂要分別看。每組只產一次，還不能說哪種參考呈現穩定有效；下一輪再試事前固定輸入視窗或部件分組，先把條件定清楚，再看結果。""" + "\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads = [
        "1/3 " + heading + "\n\n" + title + "\n\n這次把完整持劍臂先分開生成。有張圖的劍刃約187，導引約186；可是劍柄約90，導引只有40。只查劍長，會漏掉整把劍的比例。完整來源先看，再疊身體遮擋，這時就派上用場。",
        "2/3 Codex 接著固定其他輸入，把同一握持參考縮一半、放回原尺寸透明畫布。Luna 重新產控制A與處理D各一次。D四項長度比這輪A接近，但Astra估點並計入誤差後，仍全超事前容差，柄長約目標2.1倍。縮小也會改變指部細節，不能據此說模型如何使用參考。",
        "3/3 兩輪4次呼叫、4張原圖，全都沒進正式合成；沒有新動畫或使用者接受。右手形態的AI支持和未知三維分開記。每組只有一次，不推一般成功率。接著再比較事前固定的輸入視窗或部件分組，保留失敗，繼續找可用來源。 #精靈圖"]
    assert all(len(t) <= 420 for t in threads)
    text = facebook + "\n\n" + "═" * 22 + "\nThreads：主文與依序回覆\n" + "═" * 22 + "\n\n" + "\n\n".join(threads) + "\n"
    with (folder / "發文內容.txt").open("xb") as stream:
        stream.write(b"\xef\xbb\xbf" + text.encode())
    asset = lambda name, kind="REAL_EXPERIMENT_SOURCE_CROP": {"path": (assets / name).relative_to(APP).as_posix(), "kind": kind}
    story = {"number":37, "post_id":"L037", "lab_id":"layer", "series_theme":theme, "title":title,
        "folder":folder.relative_to(APP).as_posix(), "facebook":facebook, "threads":threads, "status":"draft",
        "production":"COPY_READY_IMAGES_PENDING", "published_platforms":[], "images":[], "concept":"layers",
        "source_job":BASE.relative_to(APP).as_posix(), "publication_authority":"evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem":"劍刃長度接近導引，劍柄和手臂卻仍偏長。",
        "change":"先查完整來源比例，再比較同一握持參考的呈現尺寸。",
        "remaining":"兩輪4次產圖、4來源退回；0新人物、0新動畫。每組只有一次，不推一般成功率。",
        "steps":[["先量完整來源", "R023 A刃約187對186，柄約90對40；未遮擋前就能發現。"],
                 ["只改輸入參考尺寸", "R024圖三整張縮一半，放回同透明畫布；伴隨細節變化也記錄。"],
                 ["重新產控制，照原門檻查", "A/D各一次，保留估點半徑；比較接近仍不等於可採用。"]],
        "lesson":["完整來源先查，再用身體遮擋。", "刃、柄和臂鏈分別驗，不只看劍尖。", "更接近、來源通過與人工接受分開記。"],
        "evidence":[asset("R023-A-source.png")], "cover_evidence":asset("R023-guide-A-C.png"),
        "cover_caption":"R023同窗：左為3D導引，中／右為兩張失敗來源；非人物成品",
        "cover_kind":"實際來源對照／含3D導引，未修回圖",
        "pair_evidence":[asset("R024-A-source.png"),asset("R024-D-source.png")],
        "pair_labels":["R024 A／原尺寸參考\n柄長105.4，導引39.9", "R024 D／縮半參考\n柄長83.7，導引39.9"],
        "comparison_caption":"相同原生裁窗，未依部件fit。D較近，四項長度仍超容差；不代表穩定效果。",
        "flow_evidence":asset("R024-actual-ref3-A-D.png", "ACTUAL_INPUT_REFERENCE_COMPARISON"),
        "flow_caption":"實際輸入參考A/D，不是本輪模型成果。",
        "result_rows":[["實際回圖","R023及R024共4call／4raw；無重試。"],
                       ["來源尺度","4張均退回；R024 D四項比新A接近，仍全超容差。"],
                       ["掌指與未知","4張右手形態有AI支持；腕口真值、指面接觸與3D仍未知。"],
                       ["正式成果","0新人物／動畫；使用者尚未檢視接受。"]]}
    save(metadata / "post.json", story)
    save(BASE / "stories.json", {"id":"DEVLOG-20261127-R023-R024", "series_theme":theme, "stories":[story]})
    sources=[]
    for number, groups in [("R023","AC"),("R024","AD")]:
        r=rounds[number]
        sources += [r/n for n in ["outcome.json","WORKFLOW.md","checks/geometry-report.json","checks/weapon-ratio-diagnostic.json"]]
        for g in groups:
            sources += [r/"reviews"/f"astra-{g}-observations.json",r/"attempts"/f"{number}-SE-F03-RIGHT-{g}-A01/raw.png",
                        r/"attempts"/f"{number}-SE-F03-RIGHT-{g}-A01/selected-execution-evidence.json"]
    sources += [rounds["R024"]/"checks/reference-presentation.json"]
    facts={"id":"L037-FACTS", "status":"DRAFT_PENDING_INDEPENDENT_REVIEW",
        "sources":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sources],
        "audience":"用分圖層生成2D角色的獨立開發者", "promise":"刃長接近仍要檢查柄長及臂鏈；輸入呈現改善限本對",
        "structure":"R023比例反例→R024獨立呈現對照→原判準拒絕來源→未知與下一步",
        "voice_basis":"既有layer日誌及作者手改稿；沒有宣稱讀外部個人資料",
        "observed":{"new_image_calls":4,"new_raw":4,"source_geometry_pass":0,"source_geometry_fail":4,"new_final_frames":0,"new_animations":0,"owner_accepted":0},
        "roles":{"Codex":"contracts, inputs, prompts, checks, draft and native six-card layout", "Luna":"existing gpt-6-luna role, raw calls only", "Astra":"existing independent source review and later copy/cards review"},
        "limits":["n1per group, same persistent role, not blind", "AI landmarks not independent bone truth", "input scaling also changes effective detail", "provider preprocessing/image model unknown"],
        "future_not_run":"Predeclared input viewport or changed source grouping; needs separate contract and review",
        "publication":"draft; no external publishing"}
    save(BASE/"source-receipt.json",facts)
    save(metadata/"sources.json",facts)
    previous=APP/"evidence/publications/DEVLOG-20261127-R022"
    shutil.copyfile(previous/"render.html",BASE/"render.html")
    code=(previous/"render-cards.mjs").read_text(encoding="utf-8").replace("DEVLOG-20261127-R022","DEVLOG-20261127-R023-R024")
    with (BASE/"render-cards.mjs").open("x",encoding="utf-8") as stream:stream.write(code)
    print("L037 draft authored; previous36posts preserved, six cards pending")


if __name__ == "__main__":
    main()
