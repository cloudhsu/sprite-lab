# MLAB-002：layer 發文資料夾整合紀錄

文件 ID：MLAB-002｜版本 1.0｜2026-11-27｜狀態 IMPLEMENTED／檢查見各收據，遠端提交見 Git｜分類：內部工程｜執行 root｜唯讀覆核：既有 Astra 會話。

本輪採用文件治理與 Git 紀律技能：目前規範、製作來源、發布確認及歷史收據分清權威，不改寫歷史路徑掩蓋搬移。使用者採納的決策見 [ADR-002](../../decisions/ADR-002-flat-layer-devlogs.md)。

## 目的與不變條件

將日期批次 22 篇與新 11 篇合併為 L001～L033，同層 TXT＋六張 PNG，只用一份閱讀網頁。33 TXT／198 PNG 不改位元組；01～06 兩平台已發布，其餘草稿。凍結研究實驗及歷史 receipt 不回寫。生成與重繪呼叫均為 0。

## 實際步驟與演化

| 步驟 | 實際工作與輸出 | 改善／限制 |
| --- | --- | --- |
| 1 讀取現況 | 讀規範、registry、作者 TXT、發布 ledger 及兩個 publication job；記錄 before.json 的來源 commit 與原始 metadata | 固定 231 個檔案的原／新路徑及 SHA，避免重建掩蓋作者改字 |
| 2 保留並搬移 | tools/migrate_layer_devlogs.py --apply；舊 22 篇加 L 前綴並搬出日期目錄，新 11 篇圖片搬出 images | 每篇只留七檔；move-check.json 記錄全部 SHA 相等 |
| 3 移出製作資料 | post/sources/notes 搬到 LAYER-SERIES/posts；日期批次輔助檔改 .snapshot 放 layout-archive-MLAB-002 | 發文資料夾不混入 metadata；歷史收據與內容 hash 未重寫 |
| 4 建立共同刷新 | tools/devlog_series.py 讀目前 TXT、PNG、ledger，產生單一 HTML／manifest／CSV／發布表／校驗和 | 先收齊驗證再寫投影；不寫 TXT 或 PNG，--check 不寫任何檔 |
| 5 調整消費者 | 兩 job package/sync 轉呼叫共同刷新；歷史寫入入口退役；renderer、初始化、audit、QA 配合 | 避免下次長出舊日期目錄、images 或公開 post.json；renderer 覆寫前備份原 PNG |
| 6 Astra 第一次覆核 | 原共同刷新把完整 private story 輸出到 HTML；指出後改成白名單閱讀欄位。發布平台改為按確認事件累加 | 內部來源留在 private metadata；以後分別確認 FB、Threads 時不遺失先前平台 |
| 7 Astra 第二次覆核 | 指出舊第二批 --write 逐篇寫文，後段攔截時前段可能已寫，且會覆寫歷史 source-receipt；已退役該入口並更新 README | 日常刷新不重建文章；唯讀 build 重查及純保護函式仍保留 |
| 8 自動與瀏覽器驗證 | 標準 unittest 驗證作者文字保護、身分重複、缺圖、外部路徑、Threads 格式、平台累加與刷新冪等；全部198圖 decode、抽查複製、搜尋及手機寬度 | 搬移與閱讀功能驗證，不代表重新通過美術驗收或社群平台驗證 |
| 9 提交與遠端讀回 | root 檢查 diff、原研究目錄未改、受保護位元組、staged blob；完成後 commit、push 並讀回 remote ref | 最終 commit/ref 由 Git 實際記錄，不預先填入成功狀態 |

## 檢查與權威映射

- [before.json](before.json)：此次搬移原始基線，不是目前目錄指標。
- [move-check.json](move-check.json)：初次搬移 33 TXT／198 PNG 全部相等。
- [browser/preview-browser.json](browser/preview-browser.json)：198 圖載入、33 篇、複製、搜尋、桌面／手機結果；複製測試攔截 clipboard，未操作社群平台。
- [verification.json](verification.json)：最後保留檔 hash、圖片尺寸、單一網頁、七檔布局與檢查結果。
- [archive-audit.json](archive-audit.json)：目前納管範圍、凍結 checkpoint 與日誌 checksum。

作者可複製文案唯一來源仍為各篇 TXT；發布唯一來源仍為原 publication-status.json。HTML、manifest、發布表與 private post 的文案／狀態欄只是投影。刷新時若缺圖、目錄越界或身分衝突，先失敗，不改現有投影。後續修改作者文案須明確採納，不能透過重建舊批次覆蓋。

如需恢復，先依 before.json 的 commit 與 old 路徑從 Git 讀回，另外做審閱變更，不直接 reset／clean 當前工作目錄。
