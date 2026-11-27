"""L042 draft from frozen repeated sources and zero-generation calibration."""
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    prior = APP / "evidence/experiments/R031"; trial = APP / "evidence/experiments/R032"
    assert read(prior / "outcome.json")["image_calls"] == 2
    assert read(trial / "outcome.json")["image_calls"] == 0
    assert read(trial / "checkpoints/C001/inventory.json")["method_after"] == "0.24"
    series = read(APP / "devlogs/series.json"); assert max(int(e["post_id"][1:]) for e in series["entries"]) == 41
    title = "先確認量的是不是同一個點"
    folder = APP / "devlogs" / ("L042_" + title); metadata = APP / "evidence/publications/LAYER-SERIES/posts/L042"
    assert not folder.exists() and not metadata.exists(), "Preserve existing author drafts"
    folder.mkdir(); metadata.mkdir()
    for name in ("assets", "checks", "reviews"):
        (BASE / name).mkdir(exist_ok=True)
    report = read(trial / "checks/calibration-report.json"); observation = read(trial / "reviews/astra-unmarked-observations.json")
    guide_path = trial / "inputs/unmarked-near192-to1024.png"
    guide = Image.open(guide_path).convert("RGBA")
    font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 30)
    small = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 26)
    crop = (240, 440, 650, 890); scale = 1.5
    poster = Image.new("RGBA", (900, 880), "#007f7f")
    bg = Image.new("RGBA", guide.size, "#007f7f"); bg.alpha_composite(guide)
    poster.alpha_composite(bg.crop(crop).resize((615, 675), Image.Resampling.NEAREST), (100, 80))
    draw = ImageDraw.Draw(poster); draw.text((20, 14), "同一張導引，四個不同量點", font=font, fill="white")
    mapping = read(trial / "contracts/trial-v1.json")["guide_mapping"]
    native = lambda xy: [(p+.5-o)*1024/mapping["side"]-.5 for p, o in zip(xy, mapping["origin"])]
    display = lambda xy: [(xy[0]-crop[0])*scale+100, (xy[1]-crop[1])*scale+80]
    points = [
        (native(report["coordinate_convention"]["Rshoulder"]["center_index1024"]), "3D 肩中心", "#ff5050", (400, 555)),
        (native(report["coordinate_convention"]["Relbow"]["center_index1024"]), "3D 肘中心", "#40ff70", (20, 230)),
        (observation["optional_distinct_points"]["lower_rim_visible"]["xy"], "可見下緣", "#ffbf30", (400, 660)),
        (observation["optional_distinct_points"]["elbow_transition_visible"]["xy"], "可見色塊交界", "#58deff", (360, 112))]
    for point, label, color, text_xy in points:
        x, y = display(point)
        draw.ellipse((x-6, y-6, x+6, y+6), fill=color)
        end = (text_xy[0]+10, text_xy[1]+35)
        draw.line((x+8, y, end[0], end[1]), fill=color, width=2)
        draw.text(text_xy, label, font=font, fill="white")
    draw.text((20, 783), "中心間49.55／兩個可見特徵間64.91", font=font, fill="white")
    draw.text((20, 829), "端點語意不同；保留未知，沒有互相替代。", font=small, fill="white")
    poster.save(BASE / "assets/four-landmark-calibration.png")
    for source, name in [(guide_path, "unmarked-detail.png"), (trial / "previews/marked-control.png", "marked-detail.png")]:
        im = Image.open(source).convert("RGBA"); bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
        bg.crop(crop).save(BASE / "assets" / name)
    cap = Image.open(trial / "previews/cap-surface-visibility.png").convert("RGBA")
    bg = Image.new("RGBA", cap.size, "#007f7f"); bg.alpha_composite(cap)
    bg.crop((240, 650, 520, 880)).save(BASE / "assets/cap-hidden-detail.png")
    pair = Image.new("RGBA", (1100, 610), "#eef2ef"); pd = ImageDraw.Draw(pair)
    pair_font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 22)
    raw_records = []
    for i, group in enumerate("AB"):
        path = prior / "attempts" / f"R031-SE-F03-ARM_HAND-{group}-A01/raw.png"
        im = Image.open(path).convert("RGBA"); bg = Image.new("RGBA", im.size, "#007f7f"); bg.alpha_composite(im)
        pair.alpha_composite(bg.resize((512, 512), Image.Resampling.NEAREST), (i*550+19, 48))
        pd.text((i*550+19, 14), "R031 " + group + "／固定192，長度仍未知", font=pair_font, fill="#203e43")
        raw_records.append({"path": path.relative_to(APP).as_posix(), "sha256": sha(path), "native_canvas": list(im.size), "whole_canvas_display": [512, 512], "bbox_fit": False})
    pd.text((20, 578), "本圖兩張新來源；歷史R030-B另列。正常alpha底、同原生畫布倍率，非人物合成。", font=pair_font, fill="#203e43")
    pair.save(BASE / "assets/R031-source-pair.png")
    save(BASE / "asset-receipt.json", {"status": "REAL_SOURCE_AND_REFERENCE_CALIBRATION_DISPLAYS", "driver_sha256": sha(Path(__file__)),
        "guide_source": {"path": guide_path.relative_to(APP).as_posix(), "sha256": sha(guide_path)}, "geometry_report_sha256": sha(trial / "checks/calibration-report.json"),
        "poster_native_guide_crop": list(crop), "poster_uniform_display_scale": scale, "source_records": raw_records, "measurement_or_fit": False, "new_image_calls": 0})
    theme = series["theme"]; heading = "【" + theme + "】"
    facebook = heading + "\n\n" + title + "\n\n" + """分圖層做揮劍圖，前幾輪一直卡在手臂長度。近景來源的位置已經接近，右手閉握也有可見依據，上臂的估點範圍卻仍跨過原本門檻。

所以這次先把條件固定，再讓同一個Luna會話產兩張。兩份提示詞、四張參考圖和視窗完全相同，各一次、沒有重試。新兩張的袖根到肘投影是56.30、55.27，導引49.55；把標點誤差算進來，兩張仍是未知。加上歷史的一張近景，三張原判都保留。

接著暫停加圖，回頭問一個基礎問題：畫面上量的點，和3D裡的目標點，確定是同一個位置嗎？

Codex先固定零產圖的校準契約。Astra先看未標記導引，沿用原本圖像定義標袖根切面中心和衣袖肘彎。這張導引能看見下緣，也有灰色與深藍色交界；完整切面的上界卻無法區分，原定義要用的衣褶也不存在。兩個主要點因此留空，沒有拿已知3D中心補上。

這份觀測先存檔、鎖hash，之後才加電腦算出的中心標記。審查者前面已看過姿勢與目標，這不是盲測；至少保留了先讀原圖、再揭新標記的順序。

計算結果也很有意思。模型裡的肩、肘中心間是49.5486，原換算可以算對。把標記存成PNG、讀回再取中心，也在原門檻內。另一方面，單獨渲染肩端面，這個角度的107個投影採樣都落在較近的臂表面後面，可見採樣為0。3D知道中心在哪，畫面仍可能沒有可獨立讀出的同一個點。

同一張圖上，下緣到灰藍交界則是64.91。這是另一對可見特徵，我們沒有把它套進49.55那組關節門檻，也沒有用兩數相減，宣稱量出了舊人物圖的誤差。

另外查到像素邊界和中心索引約差半格。兩個端點一起位移，長度相減會抵銷，所以這個記法差異也不能直接拿來解釋手臂為何偏長。

方法因此補了一條：先記清楚量的是3D中心、可見邊緣、材質交界，還是人為標記，再確認是否可比較。已知座標能算對、實際圖上看不出來，以及人物能不能採用，要各自留下結果。三張舊來源的未知沒有因此變成通過。

兩輪合計2次產圖、2張模型原圖；校準這輪沒有產圖，也沒有新人物或動畫。下一步會另立零呼叫的接觸排除診斷，把既有完整臂手和劍放在各自原座標看。只有計入誤差仍明確分離，才排除那組搭配；重疊或握軸被遮住，仍不足以確認握持。這一步還沒執行，也不直接進正式採用。
""".strip() + "\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads = ["1/3 " + heading + "\n\n" + title + "\n\n固定同一近景提示詞和四張參考圖，再產兩張臂手，長度仍未知。接著先做零產圖校準：Astra讀未標記導引，袖根切面上界看不清，原定義的衣褶肘彎也缺席，兩主點留空。先鎖觀測，再揭計算標記；舊目標曾看過，沒有稱盲測。",
        "2/3 設計肩肘中心間49.5486，原換算及已存PNG標記取回都通過。但本格肩端面107個投影採樣全被較近臂表面遮住。同張圖的可見下緣到灰藍交界是64.91，端點語意不同，沒有套關節門檻，也不能用兩數差去估舊人物標點偏差。半像素共通位移會在長度相減時抵銷。",
        "3/3 方法補上量點種類、可見性與同位性；三張舊近景來源的UNKNOWN保留。兩輪2call／2模型原圖，校準0call，0新人物／動畫。下一步才另立接觸排除診斷：含誤差仍明確分離可拒絕該搭配；重疊、握軸不可見仍未知，不直接採用。先確認量的是什麼，再決定怎麼改。 #精靈圖"]
    assert all(len(t) <= 420 for t in threads)
    text = facebook + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(threads) + "\n"
    (folder / "發文內容.txt").write_bytes(b"\xef\xbb\xbf" + text.encode())
    asset = lambda name, kind="REAL_CALIBRATION_DISPLAY": {"path": (BASE / "assets" / name).relative_to(APP).as_posix(), "kind": kind}
    story = {"number": 42, "post_id": "L042", "lab_id": "layer", "series_theme": theme, "title": title, "folder": folder.relative_to(APP).as_posix(),
        "facebook": facebook, "threads": threads, "status": "draft", "production": "COPY_READY_IMAGES_PENDING", "published_platforms": [], "images": [], "concept": "layers",
        "source_job": BASE.relative_to(APP).as_posix(), "publication_authority": "evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem": "三張近景的位置接近，袖根至肘仍未知；原來量的是同一種點嗎？",
        "change": "先鎖未標記圖的觀測，再用已知中心做換算與取回控制。",
        "remaining": "保留舊來源UNKNOWN；實際手劍接觸、肩甲與新八方向動畫待驗。",
        "problem_remaining": "這兩張R031新來源均UNKNOWN；歷史R030-B另列，這裡沒有新人物合成。",
        "steps": [["先固定零產圖校準", "同一SE/F03；舊門檻不改，未標記主點看不出就留null。"], ["觀測先鎖，再揭已知標記", "設計中心與圖上邊界分開，PNG實際存檔讀回。"], ["看可見性與端點語意", "107個端面投影採樣全遮；64.91是另一對特徵，不套關節門檻。"]],
        "lesson": ["先確認端點是不是同一種量。", "計算能驗對，圖像仍可能看不出。", "保留未知，再驗實際接觸。"],
        "evidence": [asset("R031-source-pair.png", "REAL_MODEL_SOURCES_NOT_CHARACTER")], "problem_evidence_caption": "R031兩張真實新來源均UNKNOWN；正常alpha底與同原生畫布縮覽，沒有按外框fit。",
        "cover_evidence": asset("four-landmark-calibration.png"), "cover_caption": "真實未改導引局部＋已知中心／AI可見特徵疊點；只作量點校準。",
        "cover_kind": "參照量點診斷／非人物生成成果",
        "pair_evidence": [asset("unmarked-detail.png"), asset("marked-detail.png")], "pair_labels": ["未標記／兩主點不可觀測", "投影中心／只驗換算取回"],
        "comparison_caption": "同一導引、同裁窗。中心49.55控制通過，不代表舊人物關節被觀測或美術接受。",
        "flow_evidence": asset("cap-hidden-detail.png", "KNOWN_GEOMETRY_DEPTH_DIAGNOSTIC"), "flow_caption": "紫色是被遮端面的投影診斷；本格512採樣107投影／0可見，非新人物貼圖。",
        "result_rows": [["這兩輪", "R0312call／2raw皆未知；R0320call校準。"], ["可觀測限制", "兩主點null；107個端面投影採樣全遮。"], ["已知控制", "中心49.55換算及PNG取回通過，無人物驗收。"], ["仍待驗證", "接觸排除診斷尚未執行；0新人物／動畫。"]]}
    save(metadata / "post.json", story); save(BASE / "stories.json", {"id": BASE.name, "series_theme": theme, "stories": [story]})
    sources = [prior / name for name in ["outcome.json", "STATISTICS.md", "checkpoints/C001/inventory.json"]]
    for group in "AB":
        sources += [prior / "attempts" / f"R031-SE-F03-ARM_HAND-{group}-A01/raw.png", prior / "reviews" / f"astra-{group}-observations.json"]
    sources += [trial / name for name in ["outcome.json", "WORKFLOW.md", "STATISTICS.md", "ASSESSMENT.md", "contracts/trial-v1.json", "checks/calibration-report.json", "reviews/astra-unmarked-observations.json", "checks/observation-lock.json", "checks/method-evolution.json", "inputs/METHOD-after-0.24.snapshot.md", "reviews/astra-final-review.json", "checkpoints/C001/inventory.json", "checks/control-io-correction/receipt.json", "checks/environment.json", "inputs/unmarked-near192-to1024.png", "previews/marked-control.png", "previews/cap-surface-visibility.png"]]
    facts = {"id": "L042-FACTS", "status": "DRAFT_PENDING_INDEPENDENT_REVIEW", "sources": [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sources],
        "audience": "分圖層精靈圖與AI美術流程開發者", "promise": "用真實導引說明量點同位性與不可觀測；已知控制不當美術通過", "voice_basis": "使用者指定layer日誌與既有作者稿，未額外檢索個人寫作資料",
        "observed": {"image_calls_R031": 2, "image_calls_R032": 0, "new_model_raw_images": 2, "new_model_unknown_sources": 2, "historical_fixed192_source_separate": 1, "unmarked_primary_points_unobservable": 2, "new_final_characters": 0, "new_animations": 0, "owner_accepted": 0},
        "roles": {"Codex": "契約／精確幾何、深度、座標、重播、文稿與六卡", "Luna": "同一既有角色於R0312call；R032未呼叫，底層影像模型歷史UNKNOWN", "Astra": "既有未標記觀測／技術覆核；本篇文圖待審"},
        "limits": read(trial / "outcome.json")["limits"], "future_not_run": read(trial / "outcome.json")["next_priority"], "publication": "DRAFT; no external posting", "new_illustration_image_calls": 0}
    save(BASE / "source-receipt.json", facts); save(metadata / "sources.json", facts)
    parent = APP / "evidence/publications/DEVLOG-20261128-R030"
    shutil.copyfile(parent / "render.html", BASE / "render.html")
    (BASE / "render-cards.mjs").write_bytes((parent / "render-cards.mjs").read_text("utf-8").replace(parent.name, BASE.name).encode())
    print(json.dumps({"status": "L042_COPY_AND_ASSETS_AUTHORED", "source_hashes": len(sources), "new_image_calls": 0, "six_cards": "PENDING"}))


if __name__ == "__main__":
    main()
