"""One-time L036 draft from actual R022 outputs; never overwrite owner copy."""
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
R = APP / "evidence/experiments/R022"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    outcome = read(R / "outcome.json")
    geometry = read(R / "checks/geometry-report.json")
    assert outcome["image_calls"] == outcome["raw_images"] == 2
    assert outcome["source_geometry_pass"] == outcome["new_formal_composites"] == outcome["owner_accepted"] == 0
    assert outcome["source_geometry_fail"] == outcome["AI_RIGHT_supported"] == 2
    for group in "AB":
        for key in ("shoulder_to_elbow_proxy", "elbow_to_grip_proxy", "pommel_guard"):
            assert geometry["groups"][group]["lengths"][key]["verdict"] == "FAIL"
        assert geometry["groups"][group]["raw_sha256"] == sha(R / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01/raw.png")
    assert all(geometry["groups"]["B"]["lengths"][key]["ratio"] > 1.6
               for key in ("shoulder_to_elbow_proxy", "elbow_to_grip_proxy", "pommel_guard"))
    series = read(APP / "devlogs/series.json")
    assert max(int(row["post_id"][1:]) for row in series["entries"]) == 35
    title = "多給一張身體參考手臂就會變對嗎"
    folder = APP / "devlogs" / ("L036_" + title)
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L036"
    assert not folder.exists() and not metadata.exists(), "Preserve author edits; initial authoring only"
    folder.mkdir()
    metadata.mkdir()
    assets = BASE / "assets"
    assets.mkdir()
    (BASE / "reviews").mkdir()
    for src, name in [(R / "previews/guide-A-B-same-window.png", "case-overview.png"),
                      (R / "previews/A-component-same-window.png", "A-source.png"),
                      (R / "previews/B-component-same-window.png", "B-source.png")]:
        shutil.copyfile(src, assets / name)
    # A readable diagnostic crop of the actual B reference; never a final sprite.
    body = Image.open(R / "inputs/04-neutral-body-context1024.png").convert("RGBA")
    bg = Image.new("RGBA", body.size, "#007f7f")
    bg.alpha_composite(body)
    bg.crop((400, 340, 630, 820)).save(assets / "B-body-context-guide-crop.png")
    theme = series["theme"]
    heading = "【" + theme + "】"
    body_copy = """把手臂、手和整把劍放在同一張來源，可以先看完整比例，再靠位置和遮擋組回人物。新的問題是：離開身體單獨畫，模型會不會把部件放大？

這次選右下視角的舉劍格。Codex 固定姿勢、畫布、材質和右手握持參考，交給同一個 Luna 各產一次。A 只有這些參考，B 另外多一張同座標的灰色身體，輸出仍只要完整持劍臂，不把灰身體畫進結果。

回圖後，B 確實比 A 接近目標。可是 Astra 對照原圖估點，發現 B 的袖根到肘、肘到握柄基準，以及劍柄長度，仍各比導引多六成以上。兩張都有可辨的右手包握，尺度卻沒有一起通過。

這也讓整片位移的限制很清楚：B 的劍尖和護手已比較接近原位置，袖根卻偏低。若只把整條手臂往上移去接肩膀，原本接近的武器也會被帶走。這次沒有把手臂縮小來掩蓋問題。

所以兩張原圖都保留，兩組都沒有進正式合成。兩次產圖有回圖，跟做出兩格可用人物，是不同的統計。量測也分開握柄基準與真正腕口，沒有對應導引的部分就留未知。

這是同一格、每組一次的小樣，還不能說多給身體參考就能穩定改善其他動作。接著會比較上下文怎麼放進輸入，而不是繼續替這兩張錯比例的圖調位置。"""
    facebook = heading + "\n\n" + title + "\n\n" + body_copy + "\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent"
    threads = [
        "1/3 " + heading + "\n\n" + title + "\n\n這次固定一格完整持劍臂，Codex 寫相同姿勢、尺度與材質條件，Luna 各產一次；B 只多一張同座標灰身體。回圖後 B 比 A 接近目標，但兩張都沒有採用。",
        "2/3 Astra 對照原圖估點：B 的袖根到肘、肘到握柄基準，以及劍柄長度，仍各比導引多六成以上。右手握持有可辨證據，尺度卻未過。劍尖和護手較接近原位置，整片移去接肩，反而會把武器一起帶走。",
        "3/3 兩次有回圖，跟兩格人物可用，要分開統計。這次保留完整來源，不縮小掩蓋比例，也不進正式合成。只有一格、每組一次，不能推成一般成功率；下一輪再比較上下文放進輸入的方式。 #精靈圖"]
    assert all(len(text) <= 420 for text in threads), "Local editorial target, not a platform limit claim"
    text = facebook + "\n\n" + "═" * 22 + "\nThreads：主文與依序回覆\n" + "═" * 22 + "\n\n" + "\n\n".join(threads) + "\n"
    with (folder / "發文內容.txt").open("xb") as stream:
        stream.write(b"\xef\xbb\xbf" + text.encode())
    asset = lambda name, kind="REAL_EXPERIMENT_SOURCE": {"path": (assets / name).relative_to(APP).as_posix(), "kind": kind}
    story = {"number": 36, "post_id": "L036", "lab_id": "layer", "series_theme": theme,
        "title": title, "folder": folder.relative_to(APP).as_posix(), "facebook": facebook, "threads": threads,
        "status": "draft", "production": "COPY_READY_IMAGES_PENDING", "published_platforms": [], "images": [],
        "concept": "layers", "source_job": BASE.relative_to(APP).as_posix(),
        "publication_authority": "evidence/publications/DEVLOG-20261126/publication-status.json",
        "problem": "完整部件產得出來，還要驗證它能否接回固定姿勢。",
        "change": "同一格、相同前三張參考；B只多同座標的灰色身體。",
        "remaining": "本次各產一次，兩張來源都未採用；沒有新人物、新動畫或使用者接受。",
        "steps": [["先固定輸入與量點", "完整右臂／手／劍相同；握柄基準和真正腕口分開。"],
                  ["原圖先量，再談對位", "以整張畫布換算比較，不依部件大小縮放，也不把肩點擬合算驗證。"],
                  ["門檻未過就留下失敗", "保留raw、實際提示詞、估點與三底；不為了合成而改短手臂。"]],
        "lesson": ["先驗完整來源，再談貼回身體。", "更接近目標，還要過絕對門檻。", "有回圖、可用成品與人工接受分開算。"],
        "evidence": [asset("A-source.png")], "cover_evidence": asset("case-overview.png"),
        "cover_caption": "SE/F03實際輸入與兩張原始部件／皆未採用",
        "cover_kind": "真實對照裁窗／未修來源；左欄為3D導引",
        "pair_evidence": [asset("A-source.png"), asset("B-source.png")],
        "pair_labels": ["A：無額外身體參考／臂鏈約2.1倍", "B：多灰身體／臂鏈仍約1.7倍"],
        "comparison_caption": "同一畫布裁窗，未登錄、未依部件縮放；B較近，兩張都未達來源門檻。",
        "flow_evidence": asset("B-body-context-guide-crop.png", "ACTUAL_INPUT_GUIDE_CROP"),
        "flow_caption": "實際B組灰身體參考裁窗／只供上下文，未貼入結果",
        "result_rows": [["實際呼叫", f"{outcome['image_calls']}次產圖、{outcome['raw_images']}張原圖；無重產。"],
                        ["來源尺度", "B兩段臂鏈與柄長仍超目標60%以上；兩組均退回。"],
                        ["掌指與未知", "兩張右手形態有AI支持；腕口真值與三維可達性仍未知。"],
                        ["正式成果", "0新人物、0新動畫；原始失敗完整保留。"]]}
    save(metadata / "post.json", story)
    save(BASE / "stories.json", {"id": "DEVLOG-20261127-R022", "series_theme": theme, "stories": [story]})
    sources = [R / "outcome.json", R / "checks/geometry-report.json", R / "contracts/trial-v2.json", R / "contracts/amendment-001.json"]
    for group in "AB":
        sources += [R / "reviews" / f"astra-{group}-observations.json", R / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01/raw.png",
                    R / "attempts" / f"R022-SE-F03-RIGHT-{group}-A01/selected-execution-evidence.json"]
    receipt = {"id": "L036-FACTS", "status": "DRAFT_PENDING_INDEPENDENT_REVIEW",
        "sources": [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sources],
        "audience": "用分圖層生成2D遊戲角色的獨立開發者", "promise": "額外身體上下文較接近，不代表來源已達標",
        "structure": "同一案例的受控輸入、實際差異與停止採用理由", "voice_basis": "既有layer日誌與作者手改稿；未宣稱讀取外部個人資料",
        "observed": {k: outcome[k] for k in ["image_calls", "raw_images", "source_geometry_pass", "source_geometry_fail", "new_formal_composites", "owner_accepted"]},
        "roles": {"Codex": "contracts, prompts, code, provenance checks, analysis, draft and native six-card layout", "Luna": "same existing gpt-6-luna role, actual raw image calls only", "Astra": "existing source visual review and later independent draft/card review"},
        "limits": outcome["limits"], "future_not_run": "same-canvas spatial context presentation", "publication": "draft; no external publishing"}
    save(BASE / "source-receipt.json", receipt)
    save(metadata / "sources.json", receipt)
    previous = APP / "evidence/publications/DEVLOG-20261127-R018-R021"
    shutil.copyfile(previous / "render.html", BASE / "render.html")
    renderer = (previous / "render-cards.mjs").read_text(encoding="utf-8").replace("DEVLOG-20261127-R018-R021", "DEVLOG-20261127-R022")
    with (BASE / "render-cards.mjs").open("xb") as stream:
        stream.write(renderer.encode())
    print("L036 source-backed draft authored; six final cards pending")


if __name__ == "__main__":
    main()
