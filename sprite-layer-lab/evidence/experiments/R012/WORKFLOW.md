# R012逐步紀錄：鞋別漏檢複查

文件ID：DOC-R012-WORKFLOW｜版本：1｜日期：2026-11-19｜維護：root｜狀態：REVIEW_COMPLETE／本輪產圖0

| 步驟 | 實際工作 | 成果與不足 |
| --- | --- | --- |
| S01 | 綁定使用者原話與剛開啟R009-V002/NW/F05的hash | [FB-057](../../decisions/FB-057-boot-pair-sidedness.md)，只否決雙靴外觀，不擴到動作與雙手 |
| S02 | root／既有Astra看final、A01／A02 raw、舊方靴；查prompt、tile映射與rig／mesh | [查核](BOOT_PAIR_REVIEW.md)及[原始審查](reviews/ASTRA-boot-sidedness.md)：成對FAIL、各鞋側別UNKNOWN；同形方塊無左右鞋楦證據 |
| S03 | 使用同一記錄器保存原始圖片／prompt／回饋與review快照，再追加新事件 | [事件](workflow-events.jsonl)、[Markdown收據](steps/R012-NW-F05-BOOT-PAIR-REVIEW-001.md)；不修改R009原檔 |
| S04 | 新回饋按原成品hash附到進度頁，原判讀另存；更新目前方法0.16與足部檢查項 | [回饋可見檢查](checks/amendment-visibility.json)；新事件在原範例只出現一次，完整接受方向仍0 |

改善：把左右鞋本體／成對辨識從接腿與投影獨立出來，保留使用者判讀和團隊UNKNOWN的不同範圍。不足：尚無新非對稱鞋楦導引，也沒有修好雙靴或完成新動畫。下一步需先補足部模型與獨立側別證據，不再只強化prompt的L/R標籤。
