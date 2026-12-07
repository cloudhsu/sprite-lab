# 階段事件與網頁投影的刷新更正

2026-11-28｜root 發現並更正｜適用 R030／R031 的進度頁投影，不改凍結來源。

R030／R031 的逐步事件、固定快照及閱讀 MD 都有保存，但 root 直接匯入 `record_event` 時，函式只寫事件與快照；只有 CLI 入口會接著呼叫 `build_stage_board`。先前回報「同一進度頁已呈現進行中」超出了當時證據。那些 IN_PROGRESS 事件是真實角色當時的狀態，沒有證明當時網頁已同步更新。

更正：明確執行 `python sprite-layer-lab/tools/build_stage_board.py`，目前 38 筆紀錄、零完整性警告，R030／R031 都在其中。瀏覽器再實際選 SE、各輪、F03，查看生成階段的原圖連結及事件列，並驗未開始的合成及未審閱的使用者狀態。實際結果與截圖見 browser.json／actual-progress.png。

這次只刷新讀取投影 `viewer/progress.json`、`PRODUCTION_PROGRESS.md`。未改 R030／R031 原圖、點位、半徑、判準、原始事件、凍結清單或接受狀態；也沒有把單格部件來源算成新的八格動畫。

以後 root 匯入 recorder 作批次寫入後，需明確刷新 stage board；對外回報網頁狀態前讀回實際 run／frame／stage。保留函式既有批次用途與 CLI 自帶刷新的行為，沒有額外改動寫入責任或新增自動產圖流程。
