"""Complete this task-directive trial; no adoption of relatively closer E."""
from pathlib import Path
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    report=read(BASE/"checks/geometry-report.json")
    obs={g:read(BASE/"reviews"/f"astra-{g}-observations.json") for g in "AE"}
    assert all(row["source_verdict"]=="FAIL_SOURCE_SCALE" for row in report["groups"].values())
    assert all(o["handedness"]["status"]=="UNKNOWN" and not o["production_composite_allowed"] for o in obs.values())
    outcome={"id":"R026-OUTCOME","status":"COMPLETED_REJECTED_SOURCE_PAIR","method_used":"0.21","action":"atk01","direction":"SE","frame":"F03",
        "intervention":"One contiguous opening task sentence, Generate versus in-place material repaint with repeated landmark/length retention; identical four references and remaining prompt",
        "image_calls":2,"raw_images":2,"automatic_retries":0,"transport_failures_before_model":0,
        "groups":{g:{"calls":1,"source_verdict":row["source_verdict"],"handedness":obs[g]["handedness"]["status"]} for g,row in report["groups"].items()},
        "component_source_candidates":2,"visible_component_extents":2,"independently_locatable_sleeve_root":2,"AI_2D_finish_supported":2,
        "AI_RIGHT_supported":0,"AI_hand_unknown":2,"confirmed_wrong_hand":0,"source_geometry_pass":0,"source_geometry_fail":2,
        "known_length_failures":sum(m["verdict"]=="FAIL" for row in report["groups"].values() for m in row["lengths"].values()),
        "unknown_required_lengths":0,"program_geometry_problem_images":2,"AI_visual_problem_images":2,"extra_BODY_or_other_parts_visible":0,
        "new_formal_output_masks":0,"new_final_character_frames":0,"new_animations":0,"owner_reviewed":0,"owner_accepted":0,"owner_acceptance":"NOT_REVIEWED",
        "selection":"REJECT_A_AND_E_KEEP_EXISTING_BASELINE","lengths_canonical1024":{g:{k:v["value"] for k,v in row["lengths"].items()} for g,row in report["groups"].items()},
        "pair_result":"E four absolute length deviations closer in this pair;3lengthFAIL and blade proxy interval-onlyPASS, unknown hand still blocks adoption",
        "attribution_limit":"A later text already saysEDIT TARGET; whole opening sentence adds repaint plus repeated position/length requirements. Not a single-word effect or evidence of tool pixel-lock mode.",
        "model_info":{"configured_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "journal_assessment":"Group with upcoming source-splitting policy trial before deciding new article; avoid repeating L037/L038 or one post per prompt",
        "next_priority":"Fresh fullarmhandsword control1call vs continuousarmhand1+completeweapon1, fullcanvas/common task directive; exact policy/refs/measurement contract pending",
        "next_common_directive_candidate":"E as exploratory common sentence only, not a validated production default",
        "limits":["n1each,persistent role,expected pose seen,not blinded/independent","2D finish supported does not fix projection","Hand identity UNKNOWN2, not proven wronghand2","No new final art or new eight-direction validation"]}
    save(BASE/"outcome.json",outcome)
    with (BASE/"STATISTICS.md").open("x",encoding="utf-8") as stream:stream.write("""# R026 分母與去留

| 項目 | 數量 | 判準／範圍 |
| --- | ---: | --- |
| 實際imagegen／raw | 2／2 | 新A1、E1；要求1024²，原生1254²保留 |
| 重試／模型前派送失敗 | 0／0 | 同一既有Luna，exact artifact及packet配對 |
| 完整首尾／袖根可觀測代理 | 2／2 | 布邊中心，不是肩關節骨真值 |
| AI 2D完成度支持 | 2 | 線稿／平塗／分區陰影已成形，與比例分開 |
| RIGHT支持／手別UNKNOWN／確認錯手 | 0／2／0 | 可讀握持不當手別證據充分 |
| 來源幾何PASS／FAIL | 0／2 | A四段FAIL；E三段FAIL、刃長僅proxy區間PASS |
| 程式問題圖／AI視覺問題圖 | 2／2 | 同兩張圖及同份AI估點，不相加成4圖 |
| 分段長度FAIL／UNKNOWN／proxy區間PASS | 7／0／1 | 共享端點不當8個獨立圖像案例 |
| 正式mask／人物／動畫 | 0／0／0 | 必要來源門檻未過而未執行，不算合成失敗 |
| 使用者檢視／接受 | 0／0 | NOT_REVIEWED |

E四段較本輪A接近，不是一般效果或生成成功率。整句任務改寫同時強調原位重繪及端點／長度，不能單歸REPAINT一詞；工具未揭露硬像素鎖定。兩張底層影像模型UNKNOWN，已讀回會話配置gpt-6-luna。
""")
    with (BASE/"ASSESSMENT.md").open("x",encoding="utf-8") as stream:stream.write("""# R026 改善與不足

本對E的79.25／128.02／81.22／196.67較A的116.79／133.41／97.44／232.55接近導引49.55／66.17／39.90／186.21，但臂鏈與柄長仍在包含估點半徑後FAIL，手別亦UNKNOWN。兩張2D完成度有可見支持，不代表部件能接回固定人物；來源皆退回。

輸入控制已可逐字驗證：同四refs同順序與路徑、同全畫布與座標，E僅一個連續開句替換，其餘prompt相同。比較的是整句強調，不是只改一個詞或工具操作模式。各一次、持久角色會話，不作穩定因果宣稱。來源內部長度不合，整片位移不能修好，不再針對本輪開句續改。

下一輪回到生成分組，優先同SE/F03新完整臂手劍控制1call，對照連續臂手及完整劍各1call。完整劍須由同mesh獨立渲染以保留手後柄段，不能裁可見ID圖代替；握點觀測及適用參考路由先另凍結。這是PROPOSAL_NOT_RUN，尚未放行。兩方案各一個來源組，成本1vs2，不把三張來源當三個獨立案例。

先與下一輪分組結果合評是否形成新日誌；目前不因兩張prompt試作另湊文章。METHOD0.21、既有64格／745ms及使用者接受0保留。
""")
    with (BASE/"REPRODUCE.md").open("x",encoding="utf-8") as stream:stream.write("""# R026 儲存來源重播

將analyze_pair.py、measure_geometry.py、viewport.py、contracts/trial-v1.json、inputs/01-RIGHT-target1024.png及A/E原生raw與astra-A/E-observations.json複製到新runtime/REPLAY-R026-*，建立checks/previews，再順序執行兩程式。比較raw-pixel-report、geometry-report、guide-A-E-canonical及A/E三底共5個輸出hash，不寫原實驗。生成隨機性與影像模型不因診斷重播而變成可重現；同本機Python/Pillow/numpy/字型，AI點位非獨立新觀察。
""")
    path=BASE/"WORKFLOW.md";before=path.read_bytes()
    with (BASE/"history/WORKFLOW-v2-E-pending.md").open("xb") as stream:stream.write(before)
    text=before.decode().replace("版本2｜","版本3｜",1).replace("狀態A_MAPPED_E_PENDING","狀態COMPLETED_REJECTED_SOURCE_PAIR")
    text=text.replace("6. 進行中：A已一次回1254 RGBA且actual packet／exact artifact配對通過，E才按原包送出。root送E後才看A；原生尺寸與alpha保留，不重送未知回執。","6. 已完成：A/E各一次回1254 RGBA、actual packet與exact artifact配對，0重試；A映射後才E，root送E後才看A。兩allowance已關，hold保持active。")
    text=text.replace("7. 未執行：Astra先在原生圖看七點、半徑、手別／握持／2D完成度／軸線，不能辨認的xy/radius留null。再依兩組相同映射量測，SOURCE必要門檻未過就停止正式合成，UNKNOWN不當PASS。","7. 已完成：Astra原生七點／半徑與2D完成度、握持及軸線觀測後，以同一映射量測。A四段FAIL，E三段FAIL、刃長僅proxy區間PASS；兩手別UNKNOWN。E較近仍未採用，原圖與3px未認證限制保留。")
    text=text.replace("8. 未執行：若有可用來源，再以原身體／左手／腳／肩甲與已驗座標流程組合，按方向相位正確遮擋；有完整證據再擴相鄰格與八向。若兩組都失敗，停止本輪開句微調，另凍結分組／上下文試驗，評估合併日誌而非每張湊篇。","8. 已停止正式合成：2來源FAIL、0正式mask／人物／動畫。停止本輪開句微調，準備下一輪完整vs分離劍的分組對照，原身體／左手／腳／肩甲與疊序均保留；未有新八向品質證據。日誌先與下輪合評，不逐張湊篇。")
    text=text.replace("仍不足：尚無新回圖，不宣稱重繪指令能鎖像素或修好比例、手別。","仍不足：兩回圖皆失敗，不宣稱重繪指令能鎖像素或修好比例、手別。")
    text+="\n\n[統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md) · [實際量測](checks/geometry-report.json) · [重播範圍](REPRODUCE.md)。\n"
    path.write_bytes(text.encode())
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    common={"round_id":"R026","actor":"root+existing Luna/Astra","action":"atk01","direction":"SE","frame":"F03"}
    for event in [{"event_id":"R026-S03-RAW-PAIR","stage":"generate","execution":"DONE","verdict":"REVIEW","operation":"Retain exact A/E artifacts and same-canvas previews","reason":"Two allotted calls spent, no retry; pair mapped before observation","inputs":["evidence/experiments/R026/contracts/preflight-v1.json"],"outputs":[f"evidence/experiments/R026/attempts/R026-SE-F03-RIGHT-{g}-A01/selected-execution-evidence.json" for g in "AE"],"checks":[{"name":"actual_calls","verdict":"PASS","value":2}]},
        {"event_id":"R026-S04-SOURCE-PAIR-REVIEW","stage":"frame_review","execution":"DONE","verdict":"FAIL","operation":"Compare all4lengths with radial estimates and actual hand/style observations","reason":"E closer in this pair, absolute arm-chain/hilt gates fail and hands unknown","inputs":[f"evidence/experiments/R026/reviews/astra-{g}-observations.json" for g in "AE"],"outputs":["evidence/experiments/R026/checks/geometry-report.json","evidence/experiments/R026/outcome.json"],"checks":[{"name":"source_geometry","verdict":"FAIL","value":"0/2"},{"name":"hand_identity","verdict":"UNKNOWN","value":"2/2"}]},
        {"event_id":"R026-S05-COMPOSE-STOPPED","stage":"compose","execution":"STOPPED","verdict":"NOT_APPLICABLE","operation":"Reject both sources, stop task-opening variations","reason":"Prepare separate source-grouping contract, do not move/stretch source to conceal errors","inputs":["evidence/experiments/R026/outcome.json"],"outputs":["evidence/experiments/R026/WORKFLOW.md","evidence/experiments/R026/STATISTICS.md","evidence/experiments/R026/ASSESSMENT.md"],"checks":[{"name":"new_final_frames","verdict":"NOT_RUN","value":0}]}]:
        print(json.dumps({"event":event["event_id"],"status":record_event(APP,common|event)["status"]}))


if __name__=="__main__":main()
