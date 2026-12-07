"""Record this trial's actual result and steps without altering frozen R023."""
from pathlib import Path
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def md(name, text):
    with (BASE / name).open("x", encoding="utf-8") as stream:
        stream.write(text)


def main():
    report = read(BASE / "checks/geometry-report.json")
    assert all(row["source_verdict"] == "FAIL_SOURCE_SCALE" for row in report["groups"].values())
    assert all(item["verdict"] == "FAIL" for row in report["groups"].values() for item in row["lengths"].values())
    observations = {g: read(BASE / "reviews" / f"astra-{g}-observations.json") for g in "AD"}
    assert all(o["handedness"]["status"] == "RIGHT_SUPPORTED" and not o["production_composite_allowed"] for o in observations.values())
    outcome = {"id": "R024-OUTCOME", "status": "COMPLETED_REJECTED_SOURCE_PAIR", "method_used": "0.19",
        "action": "atk01", "direction": "SE", "frame": "F03", "intervention": "Same full grip reference3 at1x versus0.5x on equal transparent canvas; effective detail necessarily changes",
        "image_calls": 2, "raw_images": 2, "automatic_retries": 0, "transport_failures_before_model": 0,
        "groups": {g: {"calls": 1, "source_verdict": row["source_verdict"]} for g, row in report["groups"].items()},
        "complete_component_candidates": 2, "AI_RIGHT_supported": 2, "source_geometry_pass": 0, "source_geometry_fail": 2,
        "program_geometry_problem_images": 2, "AI_visual_problem_images": 2, "extra_BODY_or_other_parts_visible": 0,
        "input_preparation_masks": 1, "new_formal_output_masks": 0, "new_final_character_frames": 0,
        "new_animations": 0, "owner_reviewed": 0, "owner_accepted": 0, "owner_acceptance": "NOT_REVIEWED",
        "selection": "REJECT_A_AND_D_KEEP_EXISTING_BASELINE",
        "lengths_normalized1024": {g: {k: v["value"] for k,v in row["lengths"].items()} for g,row in report["groups"].items()},
        "pair_result": "D four absolute lengths closer than fresh A, all four estimated intervals still fail15pct gate; no stable causal estimate",
        "ratio_diagnostic": "Blade/hilt A2.77 D2.70 versus guide4.67; shared endpoints, not independent evidence or new gate",
        "model_info": {"configured_role_model": "gpt-6-luna", "provider_returned_model": None, "backing_image_model": None},
        "journal_assessment": "Combine R023/R024 into one new diagnostic/presentation article rather than duplicate L036",
        "next_priority": "Predeclared input viewport or source grouping trial only after independent review; no automatic further calls",
        "limits": ["One new image per group, same persistent role, expected pose seen, not blinded or independent",
            "Ref3 downsampling changes effective finger detail; hidden provider preprocessing UNKNOWN",
            "AI image proxy points and estimated radial uncertainty, not statistical intervals or biological bone truth",
            "True wrist target, finger contact and3D reachability UNKNOWN", "No new accepted full character or eight-direction art validation"]}
    save(BASE / "outcome.json", outcome)
    md("WORKFLOW.md", """# R024：同一握持參考，改變前景呈現尺寸

文件ID：R024-WORKFLOW｜版本1｜2026-11-27｜狀態COMPLETED_REJECTED_SOURCE_PAIR｜維護root｜覆核既有Astra｜使用者接受NOT_REVIEWED。

1. 已完成：接續R023失敗，不回寫其凍結資料。固定SE/F03、完整右臂／手／劍、相同圖1/2/4、prompt核心及原判準；A重新產，R023A只當歷史參考。
2. 已完成：圖3 A保留原460×600透明畫布與原前景；D把整張同內容以LANCZOS縮為230×300，置於同畫布(115,150)。無裁切、鏡像、旋轉；D外框以外RGBA全0。前景縮小也改變指部細節與抗鋸齒，不能宣稱只改模型注意力。
3. 已完成：凍結trial-v1、原始／改後參考hash、5項標準guard測試、精確4refs與實際JS loader。既有Astra看輸入與程式後通過preflight，hold僅有界放行A/D各1call、無重試。
4. 已完成：同一GUI Luna先A後D，A實際工具／raw對應核定才送D。root在送D後才看A。兩張均要求1024²、回1254²，raw與exact artifact位元一致，未清邊、縮放或重畫；actual turn配置gpt-6-luna，影像底層UNKNOWN。
5. 已完成：先做整畫布三底與alpha計數，再請既有Astra分別觀察原生圖；保存7點及估計半徑。兩張完整來源、袖根可獨立定位，沒有灰BODY、額外甲或第二隻手。右手形態有可見支持，D中等信心，虎口部分遮擋；真實接觸、腕口導引與三維可達性UNKNOWN。
6. 已完成：依事前1024整畫布單位換算四項長度及區間，未按部件bbox重置尺度。D四項比本輪A接近，但計入估點半徑後四項仍超15%容差。刃／柄比A2.77、D2.70，導引4.67；診斷共用端點，不增加獨立證據。
7. 已停止正式合成：2raw完整保留、2來源FAIL、0正式mask、0新人物、0新動畫。輸入放置區mask另計1。整片位移不能改內部長度；不縮放失敗raw補救。兩個allowance已移除，hold仍active。
8. 已完成來源紀錄；封存與公開草稿審查另見本輪C001及共同階段交付紀錄。R023/R024合寫一篇「刃長接近仍有比例錯誤」，不把兩次各一張對照變成一般成功率。

```mermaid
flowchart TD
  A["1｜固定來源與判準"]
  B["2｜同畫布縮小圖三"]
  C["3｜Astra審精確封包"]
  D["4｜同Luna各一次"]
  E["5｜看完整來源與未知"]
  F["6｜量長度區間與刃柄比"]
  G["7｜門檻失敗停止合成"]
  H["8｜保留原圖與演化"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

![實際圖3 A/D，同透明畫布；輸入參考不是本輪結果](previews/ref3-A-D-same-canvas.png)

| 投影距離／1024整畫布 | 導引 | 新A | D |
| --- | ---: | ---: | ---: |
| 袖根到肘代理 | 49.55 | 111.52 | 96.85 |
| 肘到衍生握柄基準 | 66.17 | 158.91 | 140.57 |
| 柄尾到護手 | 39.90 | 105.44 | 83.69 |
| 護手到劍尖 | 186.21 | 291.93 | 225.78 |

精確值以[量測報告](checks/geometry-report.json)為準。半徑是目視估計，不是信賴區間；袖根／肘是圖像代理，肘到握柄不稱前臂骨長。袖根平移只計診斷殘差，沒有套到來源像素，擬合的袖根本身不當獨立通過。

改進：輸入呈現倍率、不可避免的細節變化、實際封包與原圖配對均可重算；不足：兩張均未保留目標尺度，縮小參考未產生可採用來源。本對各一次，不能證明模型如何取用參考，也不能外推方向／跨格一致性。下一輪候選是事前固定視窗或生成分組，須另凍結、審查；尚未執行。

來源：contracts/trial-v1.json、checks/reference-presentation.json、各attempt的prompt/inputs/tool-packet/selected-execution-evidence，reviews/astra-A/D-observations.json。[統計](STATISTICS.md) · [評估](ASSESSMENT.md) · [儲存圖重播](REPRODUCE.md)。
""")
    md("STATISTICS.md", """# R024 分母與去留

| 項目 | 數量 | 判準／分母 |
| --- | ---: | --- |
| 實際imagegen／raw | 2／2 | 新A1、D1；R023不是本輪控制 |
| 重試／模型前派送失敗 | 0／0 | 同一GUI writer，已審JS讀取封包 |
| 完整部件候選／RIGHT AI支持 | 2／2 | D中等信心；不認證指面接觸及3D |
| 來源幾何PASS／FAIL | 0／2 | 四項長度區間均超事前15%容差 |
| 程式幾何問題圖／AI視覺問題圖 | 2／2 | 同兩圖，不相加成4張；程式使用AI點位 |
| BODY或額外部件混入 | 0／2 | 原圖可見判讀，非所有alpha已驗收 |
| 輸入放置區mask／正式輸出mask | 1／0 | 不把準備輸入當成正式部件成功 |
| 新正式合成／動畫 | 0／0 | 來源未過而未執行；不計成合成失敗 |
| 使用者檢視／接受 | 0／0 | NOT_REVIEWED；無人工通過率 |

D四項絕對長度較接近但仍退回；刃柄比A2.77、D2.70對導引4.67，未修好相對比例。僅每組一張，同一持久會話，不估一般成功率。R023/R024共同階段總共4call、4raw、4來源FAIL、0新正式人物；歷史R022不混入分母。

要求1024²、實際1254²；raw及alpha未改。alpha計數只是儲存像素統計，不代替白暈或透明邊緣真值。角色配置gpt-6-luna可核；provider-returned與底層影像模型UNKNOWN。
""")
    md("ASSESSMENT.md", """# R024 改善與不足

本對D比新A縮短，但兩段代理鏈仍約導引的1.95／2.12倍，柄長約2.10倍，刃約1.21倍；四項包含估點半徑後皆FAIL。不採用兩張來源，不產正式mask或合成。兩張右手的可見支持與來源幾何失敗分開，未知解剖不當通過。

新A與先前同輸入歷史A也有差別，不能挑較好舊控制放大處理效果。D參考縮小同時降低有效指部細節，底層是否再裁切或縮放未揭露；無法由這兩張回推注意力或機制。

保留完整源手、臂與劍仍有價值：刃長與柄長可以分別量，組裝前就能拒絕不相容來源。輸入倍率、原prompt、4refs、actual wrapper、raw及估點都保留，可重跑儲存圖診斷，不能宣稱生成本身可逐位元重現。

下一輪候選為事前固定輸入視窗／單位，或改變部件共同生成範圍；二者需分輪，只改一個因素，先交既有Astra審查再有界呼叫。全新骨架整圖路徑不混進layer。原64格、745ms相位及地面／pivot基線保留，品質殘差與使用者接受0不變。
""")
    md("REPRODUCE.md", """# R024 儲存原圖的重播範圍

1. 複製analyze_pair.py、measure_geometry.py、contracts/trial-v1.json、inputs/01-RIGHT-target1024.png、A/D的raw.png與reviews/astra-A/D-observations.json，到全新runtime/REPLAY-*目錄；原實驗檔不寫入。
2. 建checks與previews，依序執行analyze_pair.py及measure_geometry.py。比較raw-pixel-report、geometry-report、guide-A-D-raw與A/D三底PNG雜湊。共同階段verify-replay.py保存實際命令、exit與相等檢查。
3. 這是儲存來源的診斷重算，不呼叫模型，不宣稱生成隨機性可逐位元重現；依賴本機相同Python/Pillow/numpy及字型。

原始raw先與exact artifact配對；七個點由既有Astra目視估計。重播程式可核相同算術，不能把相同AI點位計成新的獨立觀測或美術接受。
""")
    sys.path.insert(0, str(APP / "tools"))
    from record_workflow_step import record_event
    common = {"round_id": "R024", "actor": "root+existing Luna/Astra", "action": "atk01", "direction": "SE", "frame": "F03"}
    events = [
        {"event_id":"R024-S03-RAW-PAIR", "stage":"generate", "execution":"DONE", "verdict":"REVIEW",
         "operation":"Retain two exact raw artifacts from same existing Luna", "reason":"One allotted call per group exhausted, no retry",
         "inputs":["evidence/experiments/R024/contracts/preflight-v1.json"],
         "outputs":[f"evidence/experiments/R024/attempts/R024-SE-F03-RIGHT-{g}-A01/selected-execution-evidence.json" for g in "AD"],
         "checks":[{"name":"actual_calls", "verdict":"PASS", "value":2}]},
        {"event_id":"R024-S04-SOURCE-REVIEW", "stage":"frame_review", "execution":"DONE", "verdict":"FAIL",
         "operation":"Observe raw landmarks before computed interval comparison", "reason":"D closer than freshA, four length intervals still outside tolerance",
         "inputs":[f"evidence/experiments/R024/reviews/astra-{g}-observations.json" for g in "AD"],
         "outputs":["evidence/experiments/R024/checks/geometry-report.json", "evidence/experiments/R024/checks/weapon-ratio-diagnostic.json"],
         "checks":[{"name":"source_scale", "verdict":"FAIL", "value":"2/2"},{"name":"owner_acceptance", "verdict":"NOT_RUN"}]},
        {"event_id":"R024-S05-COMPOSE-STOPPED", "stage":"compose", "execution":"STOPPED", "verdict":"NOT_APPLICABLE",
         "operation":"Do not compose rejected sources", "reason":"Translation cannot repair lengths; no posthoc source scaling",
         "inputs":["evidence/experiments/R024/checks/geometry-report.json"],
         "outputs":["evidence/experiments/R024/outcome.json", "evidence/experiments/R024/WORKFLOW.md", "evidence/experiments/R024/contracts/hold-close-receipt.json"],
         "checks":[{"name":"new_formal_composites", "verdict":"NOT_RUN", "value":0}]}]
    for event in events:
        result=record_event(APP, common | event)
        print(json.dumps({"event":event["event_id"], "status":result["status"]}))


if __name__ == "__main__":
    main()
