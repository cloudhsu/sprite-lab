# 分圖層生成實驗：tools

此處是本Lab專屬工具；遵循根目錄LAB_GOVERNANCE.md。現行成果與完整重播入口見[研究交付](../DELIVERY_HANDOFF.md)。

- `export_locked_frame.py`：依固定來源role／SHA／整數座標，在新透明畫布合成；保存實際readlog，拒guide來源及輸出覆寫。
- `record_workflow_step.py`：保存事件、證據快照與MD步驟。函式呼叫後由root明確刷新stage board。
- `build_stage_board.py`、`build_workflow_report.py`：從權威紀錄生成同一檢視器的進度與流程圖，沒有新增接受決策。
- 各輪analysis／verify／freeze腳本保留於experiments原輪次，方法與限制以當輪契約及WORKFLOW為準。

主R051八方向64格可由`evidence/deliveries/GOAL-AUDIT-20261128/reproduce-main.ps1`沿既有exporter重播到新runtime/REPLAY-*目錄。合成重播與新AI生成分開；新產圖仍須既有Luna／Astra角色與generation-hold預審。
