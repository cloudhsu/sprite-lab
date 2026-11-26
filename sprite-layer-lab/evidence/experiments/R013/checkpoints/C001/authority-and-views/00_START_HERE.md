# 八方向劍士分層精靈圖實驗

文件 ID：DOC-ENTRY｜版本：0.13｜狀態：WORKING／單格流程已驗證，人物候選0｜日期：2026-11-19（Asia/Taipei）
用途：方法討論與實驗入口｜維護：主代理｜方法與美術接受：使用者｜分類：本機專案工作紀錄

最新實際人物修正版：[R013-V003／NW／F05](http://127.0.0.1:8765/viewer/#version=R013-V003&direction=NW&frame=0&inspection=final)。新鞋楦真實回圖2次，再以既有calf片段零生成重接85像素；左右鞋配對有支持、後脛局部接縫可用，投影殘差與小材質痕保留，使用者尚未審圖。[完整紀錄](evidence/experiments/R013/WORKFLOW.md)。不是完整八格／八方向已完成。

最新可用檢視：[製作進度／依動作方向與階段看產物](http://127.0.0.1:8765/viewer/?view=progress)。[idle三格試案](evidence/experiments/R011/IDLE_THREE_FRAME_TRIAL.md)及[階段記錄流程](WORKFLOW_VISIBILITY.md)已建立；本輪無新人物圖。

當前新增：[全動作製作規劃](ACTION_PRODUCTION_PLAN.md)，依使用者要求先安排idle、move、dash、atk01／02／03、cast、hurt及三段銜接。本輪R010只做規劃／盤點，生成0；[統一HTML最前方](http://127.0.0.1:8765/viewer/?view=workflow)可閱讀。下一個實作里程碑仍是目前atk01的NW完整八格，再完成其餘七方向。

先看[單格NW/F05八步說明](SINGLE_FRAME_WALKTHROUGH.md)與[可讀流程HTML](http://127.0.0.1:8765/viewer/?view=workflow)。最新真實新圖：[R009-V002／NW／F05](http://127.0.0.1:8765/viewer/#version=R009-V002&direction=NW&frame=0&inspection=final)，是保留的修靴失敗診斷，非更佳定稿。兩次回圖／兩版正式五層，guide像素0、重播0、靴區外0；原動作未改，投影FAIL不清除。[R009流程與統計](evidence/experiments/R009/00_README.md)。


**目前沒有通過基本解剖自檢的正式人物候選。** R005/V004腕掌旋轉與R006 A/B空手均遭使用者否決，保留為失敗案例。已停止舊提示詞後續產圖，先補完整手臂／掌指方向的證據。[Astra審查失效稽核](evidence/experiments/R006/reviews/ASTRA-review-process-audit.md) · [阻擋與恢復流程](evidence/experiments/R006/REVIEW_RECOVERY.md) · [A/B統計](evidence/experiments/R006/STATISTICS.md)。

統一閱讀：[圖像與來源](http://127.0.0.1:8765/viewer/) · [流程、評估與稽核HTML](http://127.0.0.1:8765/viewer/?view=workflow) · [Markdown索引](evidence/WORKFLOWS.md)。底層影像模型未公開；Luna為請求的執行代理，不冒充實際影像模型名稱。所有原始提示詞、回圖與來源hash留在attempt。

本案要試驗：由主代理撰寫提示詞，Luna 執行產圖，以同一套姿勢和座標契約生成部件，再用明確遮擋合成每格精靈圖。角色是白髮、解剖學右手持劍的劍士，八方向，每方向八格。已執行R001至R009的探索；畫風、鏡頭與動作美術接受仍待使用者確認。

目前 **R004已建立同一3D人體／劍的八格動作、八方向導引**，同頁可旋轉模型，並切換線稿、色塊陰影、半透明身體、完整手劍、深度、ID與實際圖層。最新為R004-G3D-V05（依回饋修正自然垂劍）。這批是幾何與動作底稿，尚非完成的白髮劍士美術；手指解剖與正式尺寸自然度仍待產圖驗收。R003四張2D身體探索保留，R002動作被使用者否定，R001手形／短臂／深度失敗也完整保留。

本機入口：[揮劍分層實驗室](http://127.0.0.1:8765/viewer/#version=R004-G3D-V05&direction=E&frame=0&inspection=lineart)。若服務未執行，可執行 `python -m http.server 8765 --bind 127.0.0.1 --directory D:\Cloud\image_test\sprite-layer-lab`，再開啟同一網址。

| 要找的資訊 | 唯一維護位置 | 權責 |
| --- | --- | --- |
| 目前建議怎麼做 | [METHOD.md](METHOD.md) | 當前方法；DRAFT 不代表使用者已接受 |
| 怎麼記錄、改版、接受與交付 | [GOVERNANCE.md](GOVERNANCE.md) | 記錄與版本管理規則 |
| 下一輪要驗證什麼 | [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md) | 實驗設計；未執行不算結果 |
| 方法怎麼演化 | [evolution.jsonl](evolution.jsonl) | 追加式變更與決策記錄 |
| 各輪實際輸入與產物 | [evidence/experiments](evidence/experiments) | 當時事實，結輪後不覆寫 |
| 本輪與前輪 | [R004](evidence/experiments/R004/00_README.md)／[R003](evidence/experiments/R003/00_README.md)／[R002](evidence/experiments/R002/00_README.md) | 共同3D動作／2D身體探索／分層失敗對照；R001亦保留 |
| 八方向共用逐格主題 | [action-timeline.json](action-timeline.json) | 同一3D相位，方向各自投影／切層；不是八套獨立猜測 |
| 各方向疊序 | [direction-layers.json](direction-layers.json) | 已確認 NW／SE，其他六方向尚待驗證 |
| 統一本機檢視器 | [viewer](viewer) | 同一網頁切換版本與方向，非接受決策權威 |
| 可填入的生成提示詞 | [templates/layer-prompt.txt](templates/layer-prompt.txt) | 範本；不是已送出的提示詞 |
| 每次生成與檢查的必要欄位 | [templates/attempt-record.json](templates/attempt-record.json) | 專案工作紀錄；不是 CloudSkill 交換格式 |

最短追溯路徑：`回饋／問題 → 假設與變更 → 方法版本 → 實驗輪次／attempt → 部件與遮罩 → 合成結果 → 檢查與人工判讀 → 下一個決策`。

本案的成功產圖不直接證明技能有效。後續交給技能維護端時，完整專案紀錄與經整理的泛用候選分開，以原始產物、來源和雜湊建立對照。技能檔尚未修改，尚未匯入任何技能證據庫。
