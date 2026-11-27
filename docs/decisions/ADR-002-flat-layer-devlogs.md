# ADR-002：layer 日誌文圖同層與單一閱讀頁

文件 ID：ADR-002｜版本 1.0｜2026-11-27｜狀態 ADOPTED／使用者指示｜分類：內部工程｜維護 root。

使用者要求將日期批次內的 01～22 篇與外面的 L023～L033 整合，圖片與文章放一起，方便 FB／Threads 發文，改好後 commit push。

採用 L001～L033 同層資料夾，每篇一份 TXT 加六張 PNG，不設 images/。layer 只保留 devlogs/index.html。來源、審查及製作資料移到 evidence/publications/LAYER-SERIES/posts/Lnnn；series.json 保存身分及對應路徑。metadata 與 HTML 從目前 TXT 和既有發布 ledger 投影，網頁只輸出閱讀欄位。

此決策取代 ADR-001 的 layer 日期批次子目錄布局；多 Lab 分工、獨立系列網頁、大主題、原始證據凍結與發文狀態規則維持。此次不改作者文字、hashtag、配圖像素或發布確認，也不產生新圖。

遷移來源 commit、231 份檔案映射與 hash 見 [MLAB-002](../migrations/MLAB-002/WORKFLOW.md)。原批次 index 等檔案封存為 .snapshot，歷史收據不批次替換路徑。初始批次寫入器停止執行，刷新由 tools/devlog_series.py 負責。

目錄與入口權威為 lab-registry.json；當前工具及相依檢查見 [目錄地圖](../ARCHITECTURE_AND_FILE_MAP.md)。人工編修 TXT 或新增卡圖後須刷新投影並執行 --check；刷新不能取代配圖內容審查或社群發布確認。
