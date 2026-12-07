# 八方向劍士分層精靈圖實驗

文件 ID：DOC-ENTRY｜版本：0.1｜狀態：DRAFT｜日期：2026-11-18（Asia/Taipei）
用途：方法討論與實驗入口｜維護：主代理｜方法與美術接受：使用者｜分類：本機專案工作紀錄

本案要試驗：由主代理撰寫提示詞，Luna 執行產圖，以同一套姿勢和座標契約生成部件，再用明確遮擋合成每格精靈圖。角色是白髮、解剖學右手持劍的劍士，八方向，每方向六或八格。方法尚未試產；畫風、鏡頭與動作細節仍待確認。

目前為 **R000 方法設計階段**。尚無產圖、圖層、遮罩或合成成品；提示詞範本尚未送出。Astra 的原始審查與主代理整合前後的方法已連同本輪保存。

| 要找的資訊 | 唯一維護位置 | 權責 |
| --- | --- | --- |
| 目前建議怎麼做 | [METHOD.md](METHOD.md) | 當前方法；DRAFT 不代表使用者已接受 |
| 怎麼記錄、改版、接受與交付 | [GOVERNANCE.md](GOVERNANCE.md) | 記錄與版本管理規則 |
| 下一輪要驗證什麼 | [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md) | 實驗設計；未執行不算結果 |
| 方法怎麼演化 | [evolution.jsonl](evolution.jsonl) | 追加式變更與決策記錄 |
| 各輪實際輸入與產物 | [evidence/experiments](evidence/experiments) | 當時事實，結輪後不覆寫 |
| 可填入的生成提示詞 | [templates/layer-prompt.txt](templates/layer-prompt.txt) | 範本；不是已送出的提示詞 |
| 每次生成與檢查的必要欄位 | [templates/attempt-record.json](templates/attempt-record.json) | 專案工作紀錄；不是 CloudSkill 交換格式 |

最短追溯路徑：`回饋／問題 → 假設與變更 → 方法版本 → 實驗輪次／attempt → 部件與遮罩 → 合成結果 → 檢查與人工判讀 → 下一個決策`。

本案的成功產圖不直接證明技能有效。後續交給技能維護端時，完整專案紀錄與經整理的泛用候選分開，以原始產物、來源和雜湊建立對照。技能檔尚未修改，尚未匯入任何技能證據庫。
