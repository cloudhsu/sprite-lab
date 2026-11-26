# 八方向劍士分層精靈圖實驗

文件 ID：DOC-ENTRY｜版本：0.3｜狀態：WORKING｜日期：2026-11-18（Asia/Taipei）
用途：方法討論與實驗入口｜維護：主代理｜方法與美術接受：使用者｜分類：本機專案工作紀錄

本案要試驗：由主代理撰寫提示詞，Luna 執行產圖，以同一套姿勢和座標契約生成部件，再用明確遮擋合成每格精靈圖。角色是白髮、解剖學右手持劍的劍士，八方向，每方向六或八格。方法尚未試產；畫風、鏡頭與動作細節仍待確認。

目前 **R001 已有 NW 三個關鍵姿勢、三版合成可供審閱**。每格圖層數依需要調整，以最終合成正確率為主；全部來源圖層與合成均保留。共用風格為線稿＋色塊陰影。這是分層／位移／遮擋試驗，尚非完整六／八格動作或八方向交付；R000 設計證據保持凍結。

本機入口：[揮劍分層實驗室](http://127.0.0.1:8765/viewer/#version=R001-V003&direction=NW&frame=0)。若服務未執行，可執行 `python -m http.server 8765 --bind 127.0.0.1 --directory D:\Cloud\image_test\sprite-layer-lab`，再開啟同一網址。

| 要找的資訊 | 唯一維護位置 | 權責 |
| --- | --- | --- |
| 目前建議怎麼做 | [METHOD.md](METHOD.md) | 當前方法；DRAFT 不代表使用者已接受 |
| 怎麼記錄、改版、接受與交付 | [GOVERNANCE.md](GOVERNANCE.md) | 記錄與版本管理規則 |
| 下一輪要驗證什麼 | [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md) | 實驗設計；未執行不算結果 |
| 方法怎麼演化 | [evolution.jsonl](evolution.jsonl) | 追加式變更與決策記錄 |
| 各輪實際輸入與產物 | [evidence/experiments](evidence/experiments) | 當時事實，結輪後不覆寫 |
| 本輪產圖實驗資料夾 | [R001](evidence/experiments/R001) | 實際圖層、遮罩、合成與呼叫資料 |
| 統一本機檢視器 | [viewer](viewer) | 同一網頁切換版本與方向，非接受決策權威 |
| 可填入的生成提示詞 | [templates/layer-prompt.txt](templates/layer-prompt.txt) | 範本；不是已送出的提示詞 |
| 每次生成與檢查的必要欄位 | [templates/attempt-record.json](templates/attempt-record.json) | 專案工作紀錄；不是 CloudSkill 交換格式 |

最短追溯路徑：`回饋／問題 → 假設與變更 → 方法版本 → 實驗輪次／attempt → 部件與遮罩 → 合成結果 → 檢查與人工判讀 → 下一個決策`。

本案的成功產圖不直接證明技能有效。後續交給技能維護端時，完整專案紀錄與經整理的泛用候選分開，以原始產物、來源和雜湊建立對照。技能檔尚未修改，尚未匯入任何技能證據庫。
