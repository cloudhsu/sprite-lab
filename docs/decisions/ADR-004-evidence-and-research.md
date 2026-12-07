# ADR-004：原始研究與技能蒸餾分開歸檔

文件ID：SPRITE-ADR-004｜版本1.0｜2026-12-07｜狀態 ACCEPTED／使用者已澄清用途｜分類：內部工程｜維護 root。

根目錄 `evidence/` 專供整個 Sprite Lab 的技能演化蒸餾，保存可轉移案例、去識別候選、來源版本與 hash 對照、審查及交付狀態。原始研究的佐證不是蒸餾成品，不搬進這裡。

各 Lab 的 `research/` 保存原始 experiments、原圖、prompt、圖層、mask、配方、檢查、reviews、失敗、checkpoints 與日誌製作來源。文章及六圖繼續放各 Lab 的 devlogs，同一閱讀網頁維持。實際根與 metadata／ledger 路徑依 lab-registry.json。

此次 root 曾把「移除各 Lab 的 evidence」誤解為將全部研究搬到根 evidence。尚未提交便依使用者澄清更正，研究歸回 Lab/research，操作紀錄放 docs/migrations/EVIDENCE-001-20261207。根 evidence 不保留那批2.12GB原始研究。各 Lab 舊 evidence 目錄移除，不留 symlink／junction。

凍結研究、舊 prompt、原圖及 receipt 位元不改。歷史 path 字串可由唯讀解析器與限定本 Lab 的 HTTP 路由查回現檔；新產圖必須使用存在的本輪實體 locator、重新審核的契約與目的地，不承接舊包的執行授權。原 generation-hold 保持 active 且 bytes 相同。

此決策修正 MLAB-001/002 中資料根名稱，不改 Lab 分工、作者文稿權威、既有發布狀態或美術接受。移址不是方法驗證或 Skill 效益證明。逐檔 hash、全59份 C001、多格式清單核對、代表重播、HTTP scope、守衛與 Git blob 證據由遷移紀錄留存。
