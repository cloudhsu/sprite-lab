# Git 納管與目錄更名紀錄

文件 ID：SPRITE-LAB-REPOSITORY-001｜版本 1｜2026-11-26｜維護 root。

使用者要求連接 `https://github.com/cloudhsu/sprite-lab`，排除多餘檔案，並明確保留日誌與正式實驗資料。初始化前，該遠端為空的私人倉庫，本機沒有 Git 倉庫。以既有本機 Git／GitHub CLI 憑證操作；連接器回傳 404，未更動倉庫可見性。

## 納管範圍

| 類別 | 處理方式與理由 |
| --- | --- |
| `sprite-layer-lab/evidence/` | 保留實驗各版、原始回圖、提示詞、參考圖、方法快照、完整圖層、mask、座標、配方、合成、動畫、失敗、統計、人工回饋、封存及更正。不能只留最新成品。 |
| 專案入口、規範、工具與 `viewer/` | 保留，可閱讀方法、重播與核對結果；網頁索引也是當前可用入口。 |
| `實驗日誌_FB_Threads_20261126/` | 保留 22 個主題、22 份發文 TXT、132 張 PNG、離線 HTML、manifest 與校驗碼。全部仍是草稿。 |
| `runtime/generation-hold.json`、runtime 輔助腳本與收尾讀回收據 | 保留，包含呼叫約束或操作證據，不能因目錄叫 runtime 就整包排除。 |
| `runtime/qa-profile/` | 排除；是測試瀏覽器個人資料與快取，約 344 MiB，包含瀏覽器自己的模型及元件，不是產圖模型權重。 |
| runtime 的 server／qa-browser 連線資料與三份執行日誌 | 排除；PID、舊路徑及連線資訊會失效，可由工具重建。 |
| Python／套件／編輯器快取、本機憑證、根目錄日誌 ZIP | 排除；ZIP 是已納管目錄的可重建副本。實驗內的診斷日誌、JSONL、PNG、NPZ 與歷史快照不套用此排除。 |

實際規則由根目錄 `.gitignore` 維護，不以人工摘要代替。`.gitattributes` 對全部檔案停用換行正規化，保留原始位元組與 SHA-256；本機也設定 `core.autocrlf=false`。不用 Git LFS，保留一般 Git checkout 可直接取得的完整素材；本機未安裝 LFS，納管檔案最大約 10.1 MiB。Git 會共用內容完全相同的 blob，無須刪掉具備來源意義的實驗副本。

## 為何目錄較大

更名後初始盤點為 22,775 檔、1,574,507,948 bytes，約 1.47 GiB。其中瀏覽器與其他暫存排除 1,659 檔、361,917,128 bytes；原有應保留資料為 21,116 檔、1,212,590,820 bytes，約 1.13 GiB，另加此次少量管理文件。歷次圖層、合成、逐步證據與封存副本是主要體積來源。

`image_test` 舊目錄已不存在，新目錄不是 junction 或 symlink。更名本身未發現產生另一份完整目錄；歷史實驗的多份產物仍按原有位置保留。邏輯檔案大小、去除相同內容後的大小與 Git 實際壓縮傳輸量不同，不能混稱。

## 更名後的路徑

檢視器由 `__file__`／`$PSScriptRoot` 決定位置，無須寫死工作區名稱。舊 `runtime/server.json` 的絕對路徑屬於失效的執行資訊，已列忽略，重新啟動才產生新值。

日誌重建工具的 `output-path.txt` 原指向舊 `image_test`。現改成相對於 `sprite-layer-lab` 的 `../實驗日誌_FB_Threads_20261126`，Python 讀取端明確以專案目錄解析，Node 工具在既有專案工作目錄解析。製作入口 `prepare.py` 也寫入相對路徑。修改前八份來源的原文及雜湊保存在 [更名前設定快照](repository-import-20261126/relocation-before.json)。

只修正仍會執行的路徑設定與讀取方式；沒有重新生成圖片、重新發布日誌、重建素材包，或批次替換歷史 raw／prompt／receipt 中的舊絕對路徑。歷史記錄描述的是當時環境，不因目錄更名改寫。

## 檢查與後續維護

在倉庫根目錄執行 `python tools/repository_audit.py`，可唯讀核對 R008–R016 的 C001 原檔與權威快照、日誌 SHA256SUMS、納管範圍、檔案大小、相同內容及有限的已知憑證樣式。

初次提交前執行 `python tools/repository_audit.py --verify-index --output docs/repository-import-20261126/audit.json`，逐檔比較工作檔原始位元組與實際 Git index blob，證明沒有因匯入而換行轉換；報告不包含自身。報告保存為本次收據，後續核對預設只印結果，不覆寫原收據。

之後新增實驗時沿用原本的輪次、attempt、workflow-events、封存及 amendment 規則，Git commit 是額外的整體版本點，不能取代逐步記錄、不能代替使用者驗收。歷史的「當時尚未建立 Git」敘述維持原意，本文件補記本次納管。推送後另以遠端 ref 及本機 HEAD 比較確認交付，沒有推送成功前不宣稱遠端封存完成。

## 首次提交後的發布確認

使用者另確認 01～03 篇已發布。以 `publication-status.json` 保存原話與紀錄時間，日誌資料夾新增 `發布紀錄.md`，並同步網頁、主題目錄與 manifest；未推定平台、連結、實際發文時間或貼出的最終版本。初次匯入收據與製作 outcome 保留當時的狀態，後續確認以新提交保存。原有 22 份 TXT 與 132 張 PNG 未更動。

後續 PUB-002 補充確認 01～03 的 Facebook、Threads 均已發布，且使用者不需要管理發布時間與貼文連結；目前投影依此更新，這兩項不列為待補。較早的確認、收據及 Git 提交保留當時資訊。

## MLAB-001 分系列整理

使用者後續確認 01～06 雙平台發布，並要求各系列獨立網頁、全部文稿與封面統一大主題。既有包移入 `sprite-layer-lab/devlogs/20261126-fb-threads`；舊入口只留轉址。其餘 Lab／比較及 shared 初始結構、目前規範與路徑權威見 [LAB_GOVERNANCE](../LAB_GOVERNANCE.md) 和 [結構圖](ARCHITECTURE_AND_FILE_MAP.md)。本文件前段大小、路徑與草稿狀態描述的是初始盤點，不回寫成今日狀態。
