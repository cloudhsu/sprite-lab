# R010逐步紀錄：全動作規劃

文件ID：DOC-R010-WORKFLOW｜版本：1.1｜日期：2026-11-19｜維護：root｜狀態：規劃完成／已審查及發布檢查；本輪無產圖

本輪只規劃。生成呼叫0、無新raw／人物層／最終格；不建立假attempt冒充實作。步驟原始事件：[workflow-events.jsonl](workflow-events.jsonl)。

| 步驟 | 工作／目的 | 實際輸出與檢查 | 狀態及不足 |
| --- | --- | --- | --- |
| R010/S01 | 保留新原話，將目前攻擊定名atk01，登記後續7種動作 | [回饋](../../decisions/FB-052-054-action-planning.md)、[動作索引](../../../action-catalog.json)；idel保留別名，其他動作格數不猜填 | DONE；未把新需求當美術已接受 |
| R010/S02 | 盤點八方向八相位，分清一般3D與細化雙手資料 | [準備度](READINESS.md)、[逐項hash](checks/readiness-v1.json) | DONE；64組一般幾何檔存在，僅NW/F05有細化空左手審查；新生成準備0格 |
| R010/S03 | 排里程碑、前置缺口、共用錨點、各動作與三段接續 | [完整規劃](../../../ACTION_PRODUCTION_PLAN.md)；三段分支不刪改現有atk01單段收回尾格 | DONE；精確接點、其他動作時長與幀數在對應實作再定 |
| R010/S04 | 沿用Astra審查相依與銜接，不重建代理會話 | [實際審查](reviews/ASTRA-production-plan.md)；修正idle全套排序、cast手別、正式時長與連接資料預留 | DONE；規劃可採用，不是新人物圖審查或使用者美術接受 |
| R010/S05 | 依審查修正、更新根入口／實驗計畫與統一HTML，檢JSON／連結後封存 | [審查變更](REVIEW_CHANGES.md)、[實際檢查](checks/planning-verification.json)、[結果](outcome.json) | DONE；新人物圖0 |

已知改善：新需求有了同一份動作清單，64段與64格分開；先完成atk01並保留單格缺陷，不同時啟動所有動作。尚不足：這是製作規劃，不證明連段自然，也沒有新64格人物成果。後續實際生成須另有已審輸入／有界試驗。
