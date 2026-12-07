# R005-NW-F03-RIGHT-ARM-A02 圖像觀測比較

資料ID：R005-NW-F03-RIGHT-ARM-A02｜來源SHA256：76fd7af6d91624992dfd8a517455e4d92dd38dacefdf149e6a8aa89dd987c8b5

既有比較器結果：**FAIL**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| Rshoulder | visible_proxy | [714, 565] | [701.7, 552.4] | 17.6 |
| Relbow | visible_proxy | [720, 486] | [703.9, 458.9] | 31.5 |
| Rhand | visible | [677, 429] | [666.0, 408.8] | 23.0 |
| guard | visible | [673, 395] | [671.6, 393.0] | 2.4 |
| tip | visible | [728, 231] | [729.8, 230.7] | 1.9 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Rshoulder→Relbow | 79.2 | 93.6 | 0.85 | 3.0 |
| Relbow→Rhand | 71.4 | 62.8 | 1.14 | 0.1 |
| Rhand→guard | 34.2 | 16.8 | 2.04 | 26.4 |
| guard→tip | 173.0 | 172.4 | 1.00 | 1.2 |

原始觀測：[raw](../../../observations/raw/ASTRA-batch-A02.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
