"""L043: one real failure lesson, using actual controls and rejected partitions."""
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    trial = APP / "evidence/experiments/R035"; prior = trial.parent / "R034"
    report = read(trial / "checks/occlusion-report.json")
    assert report["reference_control"]["actual_overlap_pixels"]==1732
    assert report["reference_control"]["actual_mutant_difference_pixels"]==1732
    assert report["reference_control"]["positive_independent_formula_max_LSB_error"]==0
    assert report["target_uncertainty_changed_pixels"]==153
    assert read(prior / "outcome.json")["target_partitions_executed"]==0
    assert read(trial / "outcome.json")["AI_rejected_partitions"]==3
    series = read(APP / "devlogs/series.json")
    assert max(int(v["post_id"][1:]) for v in series["entries"])==42
    title = "多切一層，手指反而被劍柄切開"
    folder = APP / "devlogs" / ("L043_"+title); metadata = APP / "evidence/publications/LAYER-SERIES/posts/L043"
    assert not folder.exists() and not metadata.exists()
    folder.mkdir(); metadata.mkdir()
    for name in ["assets","checks","reviews"]: (BASE / name).mkdir()
    crop = (400,288,544,432); asset_rows=[]
    for source, name in [(trial / "inputs/baseline-hand-front.png","whole-hand-crop.png"),(trial / "previews/nominal-three-layer-diagnostic.png","core-partition-crop.png")]:
        im = Image.open(source).convert("RGBA"); bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
        path = BASE / "assets" / name; bg.crop(crop).resize((576,576),Image.Resampling.NEAREST).save(path)
        asset_rows.append({"source":source.relative_to(ROOT).as_posix(),"source_sha256":sha(source),"output":path.relative_to(ROOT).as_posix(),"output_sha256":sha(path),"same_canonical_crop":list(crop),"display_scale":4,"bbox_fit":False})
    for source, name in [(trial / "previews/target-comparison-reading.png","actual-whole-vs-core.png"),(trial / "previews/control-reading.png","actual-sensitive-control.png"),(trial / "previews/boundary-sensitivity-reading.png","actual-three-scenarios.png")]:
        dst=BASE/"assets"/name;shutil.copyfile(source,dst)
        asset_rows.append({"source":source.relative_to(ROOT).as_posix(),"source_sha256":sha(source),"output":dst.relative_to(ROOT).as_posix(),"output_sha256":sha(dst),"copy_only":True})
    save(BASE/"asset-receipt.json",{"status":"REAL_CONTROLS_AND_ACTUAL_REJECTED_PARTITIONS","assets":asset_rows,"illustration_image_calls":0,"no_reference_coordinate_transfer":True})
    heading="【"+series["theme"]+"】"
    facebook=heading+"\n\n"+title+"\n\n"+"""同一隻手、同一把劍，拆得更細，反而讓劍柄切進了手指。

前一輪把整手放在劍前，能保住屈指輪廓；把整劍放在前面，深色握柄就蓋掉指節。所以這次想把接觸區再拆開：後面的部分先貼，再貼完整劍，最後補回前面的手指。

這兩輪沒有再呼叫產圖模型，用的是先前Luna產出的完整臂手與劍。Codex固定原座標、處理遮罩與合成；Astra先看原圖、標出能辨識的指腹內區，再覆核實際結果。

開始前，我們先驗合成器。拿一張已有上下露柄與指腹交界的握持參照，在手指後面放一條已知的紫色測試條。順序正確應該擋住它，刻意換錯順序則應該露出。如果兩種順序根本沒有重疊，拼回原圖再像，也沒有測到遮擋。

第一輪就在這裡停住。原本限定只用alpha等於255的指腹核心，實際交集卻是0。查數值後，參照的指腹核心是251到254，人物原手是252到254。整張PNG雖然有255，這兩個部位都沒有。正反圖相同，不能算測試成功；人物拆分也沒有繼續做。

我們保留這輪失敗，另開一輪控制。原圖透明度不改，用獨立疊色公式算出預期；半透明手指後面加底條，本來就可能透出一點顏色，不能硬要求合成後與未加底條的原圖完全相同。

這次有1,732個像素真正重疊，換錯順序也在同一範圍顯露測試條，兩種順序與獨立公式的最大誤差都是0。這支持合成計算，還沒有回答人物會不會畫對。

接著才做人物的三種遮罩情境：原指腹核心，以及內縮、外擴各4個原生像素。完整劍與手的位置、倍率都沒動，核心之外先放到劍後，只當作要檢查的假設。

問題也就出現了。核心只包含手指內部，外面仍有同一根手指的皮膚。把那些地方放到柄後，深色柄便沿著多邊形邊界切入連續指腹。內縮切得最明顯，外擴只是縮小切口，沒有增加真正的前後依據。Astra逐張檢視後，三種分割都退回。

程式仍能把完整手臂精確重組，變化也都限制在手劍重疊區。這些檢查有用，卻不能證明重疊區裡沒有畫錯。

這輪留下的方法是：可見核心不等於完整遮擋輪廓，未知的補集也不能直接叫做後掌。前、後都要有交界依據；沒有依據的地方先保留原排序作基準，不因為多切了一層就採用。

目前沒有新增正式人物或動畫，握軸、掌後深度及既有比例的未知也保留。接下來會優先讓同位手柄接觸區有更完整的生成上下文，再決定哪些地方值得拆層。
""".strip()+"\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads=["1/3 "+heading+"\n\n"+title+"\n\n同一組既有Luna手劍原圖，0次新產圖。Codex固定座標做拆分，Astra標可見指腹核心並覆核。原本想後部先貼、再貼完整劍、最後補前指，結果劍柄沿著核心邊界切進手指。三種遮罩情境都退回，沒有新正式人物。",
        "2/3 人物對照前，控制試驗也先失敗一次：指定alpha255的指腹核心沒有交集，正反圖相同根本驗不到遮擋。另開一輪保留原alpha，以獨立疊色公式驗已知紫條，才得到1,732像素真重疊與同範圍的反序差異。這只支持合成計算，不能拿來當人物握持通過。",
        "3/3 前指核心之外仍有同一根手指的皮膚；把補集全放到柄後，就造出新切口。內縮、原形、外擴三種都失敗，不能挑較好看的一張採用。程式能精確重組，也不能證明局部畫對。前、後需要各自的交界依據，未知先保留。這是一格局部診斷，尚無新人物或八方向驗證。 #精靈圖"]
    assert all(len(t)<=420 for t in threads)
    text=facebook+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(threads)+"\n"
    (folder/"發文內容.txt").write_bytes(b"\xef\xbb\xbf"+text.encode())
    asset=lambda name,kind="ACTUAL_RESEARCH_COMPARISON":{"path":(BASE/"assets"/name).relative_to(APP).as_posix(),"kind":kind}
    story={"number":43,"post_id":"L043","lab_id":"layer","series_theme":series["theme"],"title":title,"folder":folder.relative_to(APP).as_posix(),
        "facebook":facebook,"threads":threads,"status":"draft","production":"COPY_READY_IMAGES_PENDING","published_platforms":[],"images":[],"concept":"layers",
        "source_job":BASE.relative_to(APP).as_posix(),"publication_authority":"evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem":"同一組完整手劍，切出前指核心後，柄色反而切進指腹。",
        "change":"先驗真正重疊的控制，再比較整手排序與核心拆分。",
        "remaining":"三種分割均退回；原比例、握軸和完整八方向仍待驗。",
        "problem_remaining":"切得更細沒有補上缺失的遮擋輪廓，本格沒有採用新分割。",
        "steps":[["先讓控制真有重疊","第一輪alpha255交集0停止；新一輪保留原alpha，對獨立公式。"],["同原圖、原座標試拆分","內縮／原核心／外擴，共用完整手與劍，不移位fit。"],["看指腹是否連續","三種都產生無輪廓支持的新切口，全部退回。"]],
        "lesson":["核心不等於完整遮擋輪廓。","未知補集不能直接當後掌。","層數依證據決定，局部仍要看圖。"],
        "evidence":[asset("actual-three-scenarios.png")],"problem_evidence_caption":"三種同標註敏感性情境，非三張新模型圖；均未採用。",
        "cover_evidence":asset("actual-whole-vs-core.png"),"cover_caption":"真實局部對照：左為既有整手基準，右為退回的核心分割。","cover_kind":"分層診斷實圖／非正式人物成果",
        "pair_evidence":[asset("whole-hand-crop.png"),asset("core-partition-crop.png")],"pair_labels":["整手在前／既有基準","前指核心／分割退回"],
        "comparison_caption":"同一共同畫布裁窗、同倍率4×。完整劍與手位置不動，分割在連續指腹內造出切口。",
        "flow_evidence":asset("actual-sensitive-control.png","KNOWN_DIAGNOSTIC_CONTROL"),"flow_caption":"紫條是已知診斷設計，非原劍：1,732px真重疊，反序才顯露它。",
        "result_rows":[["第一輪控制","指腹核心無alpha255，交集0，人物未執行。"],["新控制","真重疊1,732px；獨立公式最大誤差0。"],["人物對照","三種核心分割均退回；同一格、同一來源。"],["本輪成果","0新產圖／正式人物／動畫；未知保留。"]]}
    save(metadata/"post.json",story);save(BASE/"stories.json",{"id":BASE.name,"series_theme":series["theme"],"stories":[story]})
    sources=[prior/name for name in ["outcome.json","WORKFLOW.md","STATISTICS.md","checkpoints/C001/inventory.json","checks/control-failure.json","checks/foreground-core-alpha.json"]]
    sources += [trial/name for name in ["outcome.json","WORKFLOW.md","STATISTICS.md","ASSESSMENT.md","contracts/trial-v1.json","checkpoints/C001/inventory.json","checks/occlusion-report.json","reviews/astra-final-review.json","reviews/astra-visible-core-observations.json","checks/observation-lock.json","checks/method-evolution.json","inputs/METHOD-after-0.25.snapshot.md","inputs/baseline-hand-front.png","previews/nominal-three-layer-diagnostic.png","previews/control-reading.png","previews/boundary-sensitivity-reading.png","checks/display-receipt.json","previews/target-comparison-reading.png","inputs/arm-raw.png","inputs/weapon-raw.png"]]
    facts={"id":"L043-FACTS","status":"DRAFT_PENDING_INDEPENDENT_REVIEW","sources":[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sources],
        "observed":{"image_calls":0,"new_model_images":0,"R034_control_invalid":1,"R034_target_NOT_RUN":True,"R035_control_overlap":1732,"R035_formula_error_LSB":0,
            "target_case_count":1,"AI_rejected_boundary_scenarios":3,"new_final_characters":0,"new_animations":0,"owner_accepted":0},
        "audience":"自行拆層與產圖的2D遊戲開發者","promise":"看懂可見核心不是完整遮擋者，以及控制通過為何仍要退回分割",
        "structure":"真實失敗剖析：多切一層的切口→控制有效性→資料缺口→退回與方法限制",
        "voice_basis":"既有layer作者稿與L042格式；未額外檢索私人寫作資料","claims":"新控制驗計算，不驗人體；分割失敗是一格三情境，不是三獨立案例",
        "roles":{"Codex":"契約、固定座標、遮罩與合成、獨立公式及文圖","Luna":"本輪未呼叫，只重用早期原圖；底層模型UNKNOWN","Astra":"既有會話原生標註、契約與三分割覆核，本篇文圖待審"},
        "limits":["真握軸及掌後深度UNKNOWN","參照非SE同視角","新八方向人物／動畫未完成","使用者尚未審閱"],
        "source_disposition":"原模型圖與先前基準未改；診斷控制紫條明示為已知設計",
        "rights_privacy":"使用者授權的本專案自製研究素材；公開七檔不含桌面/其他專案畫面；未對外發文",
        "publication":"DRAFT; no external posting","illustration_image_calls":0}
    save(BASE/"source-receipt.json",facts);save(metadata/"sources.json",facts)
    save(BASE/"handoff.json",{"mode":"New public technical-case draft, local only","reader_question":facts["promise"],"audience":facts["audience"],
        "materials":"source-receipt.json and asset-receipt.json;26direct sources; immutableR03455files/R035131files",
        "author_example":"Existing L042 in same series","style_and_format":"Traditional Chinese;oneTXT FB+3Threads;6PNG1080x1350,flat",
        "threads_length_rule":"<=420 Pythoncharacters as this draft editorial budget, not a platform-limit claim",
        "writer":"root","reviewer":"existing /root/astra_art_review","actual_approver":"User;not yet reviewed","must_preserve":"Old42authorposts and01–06publishedFB/Threads status",
        "could_not_verify":facts["limits"],"next":"Render6cards;actualindependentcopy/visualreview;registerdraft only after review"})
    parent=APP/"evidence/publications/DEVLOG-20261128-R031-R032"
    shutil.copyfile(parent/"render.html",BASE/"render.html")
    (BASE/"render-cards.mjs").write_bytes((parent/"render-cards.mjs").read_text("utf-8").replace(parent.name,BASE.name).encode())
    print(json.dumps({"status":"L043_COPY_AND_ACTUAL_ASSETS_AUTHORED","source_hashes":len(sources),"new_image_calls":0,"six_cards":"PENDING"}))


if __name__=="__main__":main()
