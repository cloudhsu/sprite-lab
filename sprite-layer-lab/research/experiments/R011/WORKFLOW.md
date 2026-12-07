# R011逐步紀錄

文件ID：DOC-R011-WORKFLOW｜版本：2｜日期：2026-11-19｜維護：root｜狀態：COMPLETE／本輪工具與檢視完成，人物新圖0

| 步驟 | 目的與實際工作 | 輸出／檢查 | 狀態 |
| --- | --- | --- | --- |
| R011/S01 | 讀現有viewer／事件格式及治理規則，保留原話與三格試案 | [FB-055](../../decisions/FB-055-stage-visibility.md)、[idle提案](IDLE_THREE_FRAME_TRIAL.md)；既有工具缺共用階段／固定收據／涵蓋度檢視 | DONE |
| R011/S02 | 共用八階段、保留多條狀態，新增可重送記錄器與證據快照 | [規則](../../../WORKFLOW_VISIBILITY.md)、[工具](../../../tools/record_workflow_step.py)；以idle提案實際寫入，無新人物圖 | DONE |
| R011/S03 | 同一viewer增進度頁，以舊R009為明確歷史案例 | [目前進度閱讀視圖](../../../PRODUCTION_PROGRESS.md)；原話／prompt／raw／圖層／成品與失敗均可追溯 | DONE |
| R011/S04 | 行為測試、真瀏覽器與沿用Astra檢查並修正 | [19項unittest／4份JS檢查](checks/code-A01/code-checks.json)、[瀏覽器A03 PASS](checks/browser-stage-A03.json)、[審查](reviews/ASTRA-stage-workflow.md) | DONE；不是美術通過 |
| R011/S05 | 納入使用者追加的動畫位移、地面線與Skill適用檢查 | [FB-056](../../decisions/FB-056-motion-ground-reference.md)、[逐項檢查表](../../../ANIMATION_REVIEW.md)、[技能來源hash](checks/skill-source-receipts.json)；以既有3D八格驗固定地面與pivot | DONE；來源宣告不是實圖量測PASS，世界位移未載入／未套用 |

本輪產圖呼叫0，無新人物raw。程式／資料工具驗證與美術驗收分開。R008～R010既有凍結資料不覆寫。

## 審查、修正與不足

- 初版曾把未做連播的F05算作整段1/8進行中；現正確為0/8未執行。事件也不能自行縮幀數分母，後來單格FAIL會覆蓋舊整段PASS。
- 整段需完整有序來源manifest、真實格圖／時長、附來源的sequence_playback判讀；不適用不算已看。重曝另列播放表；atk01維持原八相位順序。
- 封存試驗／完整方向與原始使用者決策範圍分開。最新明確整段否決可撤目前接受計數；現況0/64，沒有新人物候選。
- 每筆journal可回當時的prompt／raw／原話，A01與A02各自完整列出；來源快照防止日後mutable文件改動破壞追溯。
- 瀏覽器A01因深連結／疑似舊資源快取未進新頁籤，加入資源版本後修正。A02讀到前一版本的非同步地面疊圖；切換期間隱藏舊基準、標記新版本／格後修正，A03通過。兩份失敗報告仍保存，不當產圖失敗計數。
- 早期讀檔路徑、patch匹配與Windows內嵌Python引號失敗均未更動人物證據；改用正確路徑、精確patch與既存／保存腳本後繼續。尚未執行新的正式人物QC、遊戲尺寸與動態可讀性，保留待驗。

本輪正在建置記錄機制，軟體實作摘要依實際工具結果回填並標記；idle設計這筆已透過記錄器當場保存，後續人物流程沿用同一筆事件→Markdown收據→進度資料的路徑，不另手填第二份進度。
