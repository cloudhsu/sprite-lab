"""One L040 draft from the frozen cap and viewport studies; no invented result."""
from pathlib import Path
import hashlib
import json
import shutil
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    a=APP/"evidence/experiments/R028";b=APP/"evidence/experiments/R029"
    assert read(a/"outcome.json")["image_calls"]==read(b/"outcome.json")["image_calls"]==2
    assert read(b/"checkpoints/C001/inventory.json")["source_proxy_supported"]==1
    assert read(b/"outcome.json")["new_final_character_frames"]==0
    series=read(APP/"devlogs/series.json");assert max(int(e["post_id"][1:]) for e in series["entries"])==39
    title="一張武器來源，走到尺寸檢查通過"
    folder=APP/"devlogs"/("L040_"+title);metadata=APP/"evidence/publications/LAYER-SERIES/posts/L040"
    assert not folder.exists() and not metadata.exists(),"One-time authoring, preserve owner drafts"
    folder.mkdir();metadata.mkdir()
    for n in ["assets","checks","reviews"]:(BASE/n).mkdir(exist_ok=True)
    for source,name in [(a/"previews/guide-and-source-cap-pair.png","R028-cap-source-pair.png"),(b/"previews/actual-guide-viewports.png","actual-viewports.png")]:shutil.copyfile(source,BASE/"assets"/name)
    contract=read(b/"contracts/trial-v1.json");common_crop=(410,150,515,410);assets=[]
    guide=Image.open(b/"inputs/01-A-target1024.png").convert("RGBA");panels=[("3D導引／非成品",guide)]
    for group in "AB":
        raw=b/"attempts"/f"R029-SE-F03-WEAPON-{group}-A01/raw.png";mapping=contract["coordinate_mapping"][group]
        im=Image.open(raw).convert("RGBA");canvas=Image.new("RGBA",(1024,1024),(0,0,0,0))
        canvas.paste(im.resize((mapping["side"],mapping["side"]),Image.Resampling.NEAREST),tuple(mapping["origin"]))
        panels.append((group+("全畫布／未知" if group=="A" else "固定近景／代理支持"),canvas))
        assets.append({"source":raw.relative_to(APP).as_posix(),"source_sha256":sha(raw),"mapping":mapping,"common_display_crop":list(common_crop),"used_for_measurement_or_fit":False})
    board=Image.new("RGBA",(990,850),"#eef2ef");draw=ImageDraw.Draw(board);font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",21)
    for index,(label,im) in enumerate(panels):
        bg=Image.new("RGBA",im.size,"#007f7f");bg.alpha_composite(im);crop=bg.crop(common_crop)
        if index:crop.save(BASE/"assets"/("AB"[index-1]+"-canonical-detail.png"))
        board.alpha_composite(crop.resize((315,780),Image.Resampling.NEAREST),(index*330+7,45));draw.text((index*330+7,12),label,font=font,fill="#203e43")
    draw.text((12,826),"同canonical1024／同閱讀裁窗；不是按回圖fit。兩張均未與手臂或人物組合。",font=font,fill="#203e43")
    board.save(BASE/"assets/R029-canonical-triptych.png")
    save(BASE/"asset-receipt.json",{"status":"REAL_SOURCE_DIAGNOSTIC_ASSETS","driver_sha256":sha(Path(__file__)),"sources":assets,
        "shared_display_transform":"Common crop105x260 enlarged3x NEAREST for reading; source coordinates are fixed before display crop","final_game_asset":False,"new_image_calls":0})
    theme=series["theme"];heading="【"+theme+"】"
    facebook=heading+"\n\n"+title+"\n\n"+"""分圖層做揮劍動畫，我希望每個零件本身的比例先合理，再放回人物的位置。前面把臂手和劍分開生成後，先遇到的是一把刃長接近、柄長仍偏長的劍。

這兩輪，先從柄尾的小地方查起。原本的3D握柄只有圓柱，沒有獨立金屬端帽。我們保留原柄尾中心，在導引上加一個明確灰帽，再做新A、B各一次。B的端帽位置和柄長估值較近，估點範圍卻仍跨過容差，只能記未知，沒有拿去組人物。

接著換問題：同一份完整武器導引，改成較近的視窗，模型會不會比較容易保留短柄？

Codex先只讀導引，選定352×352的固定範圍。完整劍的2,852個非透明像素都在裡面；灰色人物參考則只留下頭與部分肩膀，約四分之一。A看原完整畫布，B看同座標的近景，材質和金屬樣本維持相同。這同時改了武器占比、取樣和身體上下文，不能把結果全歸給放大。

條件交給Astra審完，再由同一個Luna會話各產一次。回圖先保留原生尺寸，按事前固定的視窗倍率與原點換回共同畫布，再用原本門檻檢查。

這次B的柄尾中心到護手是41.05，導引39.90；護手到刃尖是186.28，導引186.21。兩段的估點範圍、必要端點位置及三點軸線上界，都在原門檻內。A的柄長和端帽位置仍是未知。我們保留B作為下一步的武器來源候選。

數字也要拆開看。B的軸線中央偏差其實沒有比A更小；它能通過上界檢查，也受益於近景讓標點換回原畫布後的估計誤差較小。畫得較接近，和看得更清楚，是兩件都要記錄的事。

透明邊另外看過。B有RGB純藍、純白的像素，alpha卻只有1／255。放到淺色、深藍和青綠底，這兩點每個色彩通道最多只改變一階，所看刃緣也沒有形成連續色帶。我們保留原RGBA，沒有因為單看RGB顏色就動刀。

兩輪合計4次產圖、4張武器來源，只有一張得到完整必要幾何代理的支持；沒有新人物或動畫，也沒有使用者美術接受。每組一次、同一個動作格和持續會話，還不能算普遍成功率。

B的皮革細節較簡略，搭到其他零件時仍要看畫風。下一步回到完整臂手的比例和右手形態，來源有支持後，再實際檢查握持、手指遮擋與肩甲接合。這次先把一張武器來源及它原本的位置記清楚。"""+"\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads=["1/3 "+heading+"\n\n"+title+"\n\n先試明確柄尾端帽，較接近但仍未知；再用同一完整武器導引，比全畫布與固定352近景。劍的2,852個非透明像素全保留，灰身體只留約四分之一。這一起改了占比、取樣與上下文，不能只歸因放大。",
        "2/3 回圖按事前倍率和原點換回共同畫布。B柄長41.05、導引39.90，刃長186.28、導引186.21；估點範圍、端點位置與軸線上界在原門檻內。A仍未知。B軸線中央偏差沒有更小，上界通過也受益於換回原畫布後的估點誤差較小。畫得較近、量得更清楚，分開記。",
        "3/3 B所看刃緣三底未見連續暈；兩個藍／白RGB點alpha僅1／255，實際每通道最多改底色一階，原圖保留。兩輪4call／4來源，一張必要幾何代理有支持，0新人物／動畫，未算使用者接受。下一步完整臂手與實際握持、肩甲接合；B皮革細節及跨部件畫風也待看。 #精靈圖"]
    assert all(len(t)<=420 for t in threads)
    text=facebook+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(threads)+"\n"
    (folder/"發文內容.txt").write_bytes(b"\xef\xbb\xbf"+text.encode())
    asset=lambda name,kind="REAL_FIXED_INVERSE_DISPLAY":{"path":(BASE/"assets"/name).relative_to(APP).as_posix(),"kind":kind}
    story={"number":40,"post_id":"L040","lab_id":"layer","series_theme":theme,"title":title,"folder":folder.relative_to(APP).as_posix(),
        "facebook":facebook,"threads":threads,"status":"draft","production":"COPY_READY_IMAGES_PENDING","published_platforms":[],"images":[],"concept":"layers",
        "source_job":BASE.relative_to(APP).as_posix(),"publication_authority":"evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem":"刃長接近、短柄仍偏長，完整武器怎麼回同一套尺寸判準？",
        "change":"同一完整武器：新全畫布對固定近景；用原判準和事前inverse比較。",
        "remaining":"保留一張武器來源候選；臂手、實際握持、跨部件與跨格畫風仍待驗。",
        "steps":[["先分清柄尾中心與材質接縫","R028明確端帽讓名目誤差較近，仍未知；主點不換成較接近的接縫。"],
            ["完整武器選固定近景","R029武器2852alpha像素全保留；灰身體保留25.27%，取樣／占比／上下文共同變。"],
            ["回共同坐標逐項檢查","原生標點及半徑只換算一次；尺度、位置、軸與透明可見性各自記。"]],
        "lesson":["相同判準，才看得出來源改善。","觀測更清楚，不等於畫得更直。","一個零件有支持，接合還要實際試。"],
        "evidence":[asset("R028-cap-source-pair.png")],"problem_evidence_caption":"前輪R028：上A原柄底、下B明確端帽。A尺度FAIL、BUNKNOWN；皆未採用。",
        "cover_evidence":asset("R029-canonical-triptych.png"),"cover_caption":"左3D導引，中A未知、右B幾何代理有支持；同坐標裁窗，尚未組人物",
        "cover_kind":"真實來源對照／一張武器代理支持，非人物完成圖",
        "pair_evidence":[asset("A-canonical-detail.png"),asset("B-canonical-detail.png")],
        "pair_labels":["A全畫布／柄長48.54未知","B固定近景／柄長41.05代理通過"],
        "comparison_caption":"導引柄長39.90。兩張先固定inverse回同canonical1024，再取同閱讀窗；沒有依回圖fit。",
        "flow_evidence":asset("actual-viewports.png","ACTUAL_INPUT_GUIDES_NOT_AI_RESULT"),"flow_caption":"實際輸入；B的灰身體只有頭肩，沒有輸出為人物像素。",
        "result_rows":[["兩輪來源","4call／4raw：尺度FAIL1、UNKNOWN2、代理支持1。"],
            ["本輪A／B","柄長48.54未知→41.05代理通過；目標39.90。"],
            ["軸與透明邊","B條件上界2.62px；三底所看刃緣未見連續暈。"],
            ["後續／未執行","完整臂手、握持與肩甲待驗；0新人物／動畫。"]]}
    save(metadata/"post.json",story);save(BASE/"stories.json",{"id":"DEVLOG-20261128-R028-R029","series_theme":theme,"stories":[story]})
    sources=[a/n for n in ["outcome.json","STATISTICS.md","ASSESSMENT.md","checks/geometry-report.json","checkpoints/C001/inventory.json"]]
    sources += [b/n for n in ["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","contracts/trial-v1.json","checks/geometry-report.json","checks/guide-only-viewport-selection.json","checks/alpha-sample-contribution.json","reviews/astra-final-review.json","checkpoints/C001/inventory.json"]]
    for g in "AB":
        sources += [b/"reviews"/f"astra-{g}-observations.json",b/"attempts"/f"R029-SE-F03-WEAPON-{g}-A01/raw.png",b/"checks"/(g+"-full-artifact-path.json")]
    sources += [APP/"METHOD.md"]
    facts={"id":"L040-FACTS","status":"DRAFT_PENDING_INDEPENDENT_REVIEW","sources":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sources],
        "audience":"做分圖層精靈的開發者","promise":"一張完整武器的幾何代理支持，和原生觀測／可見alpha／正式採用分開",
        "voice_basis":"沿用使用者指定的layer日誌及既有作者稿格式，無額外個人寫作檢索",
        "observed":{"image_calls":4,"raw_images":4,"fixed_case_count":1,"source_scale_fail":1,"source_scale_unknown":2,"source_proxy_supported":1,"new_final_frames":0,"new_animations":0,"owner_accepted":0},
        "roles":{"Codex":"guide framing/contracts/math/provenance/tests/draft/native six-card layout","Luna":"same existing role,4calls acrossR028/R029; backing image modelUNKNOWN","Astra":"same existing source/method reviewer, copy/six-card review pending"},
        "limits":read(b/"outcome.json")["limits"],"future_not_run":read(b/"outcome.json")["next_priority"],"publication":"DRAFT, no external posting","new_illustration_image_calls":0}
    save(BASE/"source-receipt.json",facts);save(metadata/"sources.json",facts)
    previous=APP/"evidence/publications/DEVLOG-20261127-R026-R027"
    shutil.copyfile(previous/"render.html",BASE/"render.html")
    code=(previous/"render-cards.mjs").read_text("utf-8").replace("DEVLOG-20261127-R026-R027","DEVLOG-20261128-R028-R029")
    with (BASE/"render-cards.mjs").open("x",encoding="utf-8") as stream:stream.write(code)
    print("L040 source-grounded draft authored; six cards pending")


if __name__=="__main__":main()
