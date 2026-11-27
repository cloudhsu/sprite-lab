# 實際目錄、來源與改名銜接

文件 ID：SPRITE-LAB-MAP-001｜版本 1.0｜2026-11-27｜狀態 CURRENT STRUCTURE｜維護 root。

## 主入口與權威

- 根目錄 lab-registry.json：Lab 路徑、系列主題、獨立日誌入口。LAB_GOVERNANCE.md 管跨 Lab；layer 既有 GOVERNANCE/METHOD 管自己的方法，未改變方法驗證結論。
- sprite-layer-lab/evidence/experiments：既有 R000～R016 原始實驗與封存，本次不搬動或改寫。
- sprite-layer-lab/evidence/publications/DEVLOG-20261126：既有日誌來源、render、publication-status 與收據。發布 ledger 管確認，TXT 管可複製文稿，stories/manifest/HTML 為投影。
- sprite-layer-lab/devlogs/20261126-fb-threads：舊根目錄素材包的新位置，保留 01～22 主題資料夾。devlogs/index.html 為 layer 系列入口。
- 其他 Lab 的 devlogs/index.html 各自獨立；新 Lab 的零產圖狀態明確展示。
- shared：來源索引與樣板；既有模型會話及來源仍在原位，尚未抽取新執行框架。

## 路徑消費者

output-path.txt 被 build.py、compile_stories.py、package.py、finalize.py、sync_publication.py、render-cards.mjs、qa-package.mjs 讀取。Python 以 layer 根目錄解析，Node 在 layer 工作目錄解析；統一改為 devlogs/20261126-fb-threads。prepare.py 的新批次路徑同步更新。

repository_audit.py 改讀新包；README／系列入口指向新路徑。舊根目錄入口曾留轉址，後依使用者要求刪除；正式資料不在該舊目錄。歷史成果／receipt 的絕對路徑、舊 SHA 清單及當時發布狀態維持原值，不是目前輸出設定。

## 工具責任

- initialize_labs.py：只建立缺少的初始檔，存在時不覆寫，不執行產圖。
- devlog_format.py：明確套用 FB 與 Threads 主文大主題，保留正文與 hashtags，留前後 hash。
- sync_publication.py：從 TXT 同步預覽／數量，從發布 ledger 同步狀態；不回寫 TXT，不重設作者基準。
- render-cards.mjs --page=1：只重繪封面；舊完整 renderer 仍保留，作者保護阻止未採納手改被舊生成器覆寫。
- repository_audit.py：核對納管、凍結原檔、日誌 hash 與位元組，不是美術驗收。

## 遷移與恢復

MLAB-001 的 before.json 保存移動前 160 檔及來源 commit。文字只加大主題；22 張封面重繪；其餘 110 PNG 必須 byte 相同。原封面及稿件可由來源 commit 取回。

恢復時先按 before.json 的 commit/path 讀取原始物件，不在工作中目錄直接 reset／clean。移回或格式回退另作可審閱變更。move、文字及封面各留收據。

原計畫的「舊包不搬」及「日誌共同網頁」由使用者後續改名與獨立系列網頁指示取代，見 ADR-001。實驗動畫共同檢視不因此宣稱跨 Lab 整合已完成。
