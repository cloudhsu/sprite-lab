# 日誌篇號標頭調整與作者改稿保留

文件 ID：DEVLOG-NUMBERED-HEADINGS-20261209｜版本 1.0｜2026-12-09｜root 維護｜狀態：本機格式修改與來源追溯，不代表線上貼文更新或作者美術驗收。

依使用者指示，各系列 Facebook 與 Threads 主文標頭改為 `【系列大主題-篇號】`，保留各篇子標題。共 73 篇、146 行標頭；438 張 PNG 沒有變動。閱讀網頁同步顯示相同標頭，現行產生器拒絕與篇號不符的標頭。SHA256SUMS 依相對 POSIX 路徑排序，避免 Windows／Linux 排序差異。

- [receipt-A01.json](receipt-A01.json)：原工作區第一次實際改標頭的收據；L011 在執行前已有作者改字，故此收據的 before 不保證等於 Git 基線。L012 在此收據之後又有作者改稿，後續不覆寫收據或現稿。
- [shared-tree-A01.json](shared-tree-A01.json)：識別 L011、L012 的正文改動，保留原工作區，隔離本次格式提交。
- [receipt-A02.json](receipt-A02.json)：獨立 worktree 從已提交作者稿套用同一標頭規則；這是本次提交的逐稿 before／after hash。沒有納入兩篇尚在編輯的正文改動。
- [browser-A01.json](browser-A01.json)：隔離版本實際瀏覽器核對 56／17 篇標頭、搜尋、FB／Threads 複製文字、951 個本機文圖連結及第一張圖片解碼。測試只開自己的頁籤，複製測試在頁內攔截，不寫系統剪貼簿。
- [validation-A01.json](validation-A01.json)：標準 unittest、投影檢查與本批逐稿／圖檔 hash 核對。沒有新增產圖或美術驗收。

原工作區的作者改稿繼續以 TXT 為來源；刷新 reader 時會採用現稿，與隔離提交中的作者基線差異保留為未提交變動。後續作者明確要求提交改稿時，再連同對應投影提交，不以本次篇號授權代替正文提交授權。

總盤點見專案根目錄的 `全實驗室動作八方向製作盤點.md`；原始研究留在各 Lab/research，根 evidence 不收本次原始盤點資料。
