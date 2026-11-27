# 近期精靈圖實驗日誌：Facebook／Threads素材包

2026-11-27 MLAB-002 當前入口：01～33 已統一為 devlogs/L001_主題～L033_主題，TXT 與六張 PNG 同層，唯一網頁 devlogs/index.html。日常更新於倉庫根目錄執行 `python tools/devlog_series.py`。原 build/compile/prepare/finalize 初始化寫入入口退役；package/sync 轉呼叫共同刷新。下文保留各次歷史狀態與路徑，不能作目前輸出設定。

2026-11-27 MLAB-001：依使用者指示，素材包歸入 `sprite-layer-lab/devlogs/20261126-fb-threads`；系列入口是 `sprite-layer-lab/devlogs/index.html`。22 篇 FB／Threads 主文及 22 張封面皆加「2D 精靈圖研究｜分圖層生成實驗」，包含已發布的本機素材；正文、hashtags 與其餘 110 圖保留。01～06 雙平台發布狀態不變，本機修訂不代表線上貼文已更新。現行組織規範見根目錄 LAB_GOVERNANCE.md；下方較早的輸出位置與狀態描述維持歷史語意。

單獨重繪封面：在 layer 目錄執行 `node evidence/publications/DEVLOG-20261126/render-cards.mjs --page=1`。先確認本機 8765 與 QA 9228 已就緒。日誌元件直接由 HTML 來源重繪，沒有新增 AI 角色圖呼叫。

2026-11-27：使用者表示「發到第6份日誌了」（PUB-003），並補充「fb thread都發布了」（PUB-004），目前 01～06 的 Facebook、Threads 均已發布，草稿剩 16 篇。下方較早的進度保留為歷程，以發布紀錄為準。[後續研究與日誌規劃](../../../../docs/後續研究與日誌規劃.md)包含現成可接續的第 07～11 篇及新試驗選題。

人手修改維護：預覽與複製內容現在直接讀取當前 TXT，不回寫 TXT。重建保護使用獨立 `authored-text-baseline.json`，發布狀態更新不會重設它；已拉回的固定 hashtag 修改尚未採納到舊作者程式前，完整重建會停止並保留手改稿。初次版本與後續 owner 稿由 Git 保存；本次沒有重建圖片。原工作區第 05 篇另有未提交的一處文字修改，未納入本次提交、未覆寫。

最新確認：01～03 的 Facebook、Threads 均已發布（PUB-002）；依使用者偏好不管理發布時間與貼文連結。下方 PUB-001 的平台未知描述是較早的紀錄，現由 PUB-002 補充；不再列為待補。

2026-11-26 追加：使用者在對話中確認「順便幫我紀錄一下,我發文發了三篇」「01-03發了」。目前 01～03 為已發布、04～22 為草稿；[原始發布紀錄](publication-status.json)保存確認原話與紀錄時間，平台、連結、實際發文時間未提供。[可讀發布紀錄](../../../../實驗日誌_FB_Threads_20261126/發布紀錄.md)與素材包網頁、CSV、manifest 同步顯示。下文與 outcome／EV-040 描述初次製作時的草稿狀態，保留當時記錄。

發布確認更新後執行 `python evidence/publications/DEVLOG-20261126/sync_publication.py`，由原始紀錄更新閱讀用投影與校驗碼，不改發文 TXT 或 PNG。完整重建在封裝 ZIP 前同步，單篇重建也會同步；日後重建不會把已發布狀態重設草稿。`finalize.py` 是初次製作的收尾腳本，後續發布維護使用同步工具，不重跑初次事件。

文件ID：DEVLOG-20261126-ENTRY｜版本1｜日期2026-11-26｜維護root｜狀態DRAFT PACKAGE COMPLETE｜發布使用者決定。

交付位於工作區上一層的`實驗日誌_FB_Threads_20261126`。22個主題各含`發文內容.txt`與6張1080×1350 PNG，共132張。每篇TXT包含Facebook版本、Threads主文及兩則回覆；離線index.html支援搜尋、複製及看圖。另有checked ZIP。

文稿以使用者和AI實際處理的左右手、遮擋、三維導引、動作、鞋型、八向、肩甲、資料管理與透視UI為主。原始實驗與新概念插畫用途分開，未把提案或回圖當驗收。五次概念圖呼叫中，雙手持劍的motion圖未使用；四張概念圖只作有標示的插畫素材。沒有新生成實驗角色圖，沒有發到社群。

[來源收據](source-receipt.json)、[每篇文稿與來源](stories.json)、[系列索引](series-index.csv)、[製作與修正註記](editorial-notes.md)、[概念圖提示詞](generation-plans.json)、[精確生成來源](generation-results.json)、[配圖來源](image-source-manifest.json)、[全部配圖渲染](render-merged.json)、[內容掃描](content-health.json)、[離線預覽驗證](preview-browser.json)、[結果](outcome.json)。

獨立編輯／發布審查PENDING，全部保持draft；當前代理清單沒有可重用的Astra，因此沒有另建替代會話。這不等於使用者美術接受、發布清關或Skill已優化。

全包重建：`python evidence/publications/DEVLOG-20261126/build.py`。單篇重建：`python evidence/publications/DEVLOG-20261126/build.py --story 1`。文字若被手動改過，build會提示先保存／採納修改，不直接蓋掉；新來源改變時assert會要求重新確認。

本次製作遇過CDP reload與導航競爭，以及一次在缺少新capture時提前重繪；失敗紀錄保存。現已使用同一QA瀏覽器中的工作自有新頁，單獨擷取真實圖層透視和固定地面參考，再重繪相關卡片。圖面無溢出，離線複製功能測試不寫系統剪貼簿。
