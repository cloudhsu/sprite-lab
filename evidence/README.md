# Sprite Lab 共用經驗證據

這裡整理**整個 Sprite Lab** 的可轉移經驗，涵蓋 layer、pose、共用工具、文件與角色協作。原始實驗、失敗、提示詞、原圖、圖層、配方、檢查及日誌製作來源都留在各 Lab 的 research/；公開文章與六圖仍在其 devlogs/。這裡只收技能蒸餾案例及來源對照，不存原始研究的佐證檔或另一套原圖。

- [首輪提煉報告](distillations/SL-D001/MINING_REPORT.md)：案例、觀察、改善與不可外推的界線。
- [案例與原始證據](distillations/SL-D001/case-notes.json)：每案一個主要問題，保留正／負向、建議 Skill owner 與相鄰反例。
- [來源清單](distillations/SL-D001/SOURCES.json)：repo-relative 路徑、SHA-256、原始 Git 來源與是否為未提交工作。
- [候選對照](distillations/SL-D001/CROSSWALK.json)：本地案例對應去識別候選的固定 ID、檔案及 hash。
- `manual-review/`：依 developing-eval 工具格式保存的去識別候選。未找到私有敏感詞政策，本批標示 `MANUAL_REQUIRED`，等待人工隱私與 owner 審查。

這是優化技能的**輸入素材**。尚未建立正式 Eval、修改 Skill、執行技能 RED/GREEN 或證明技能效益；未向外部 Inbox 傳送，也未建立 ZIP。作者尚未驗收本輪整理。後續審查或修正另加收據，不覆寫已凍結候選。

移址後以 `python -B -X utf8 tools/verify_evidence_migration.py` 核對保留的研究 bytes、凍結清單及蒸餾來源。凍結的 capture_batch.py 保留原文與舊路徑；本次唯讀相容入口不改它。來源若在後續正常演化而變更，應讀回所記 Git 版本或另加來源修訂，不能重寫本批 hash。

歸檔權威見 [ADR-004](../docs/decisions/ADR-004-evidence-and-research.md)。蒸餾來源若引用已正常演化的治理或工具，以 SOURCES 中 source_commit 讀回原 Git blob 核對，不把當前版本當成當時證據，也不重寫舊 hash。
