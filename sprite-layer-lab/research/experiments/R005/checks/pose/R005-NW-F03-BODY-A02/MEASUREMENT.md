# R005-NW-F03-BODY-A02 圖像觀測比較

資料ID：R005-NW-F03-BODY-A02｜來源SHA256：72946cf6c19d7f4b8dcc1a00de803b6596b64af9d651b6a4b04e4cb31399629b

既有比較器結果：**REVIEW**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| head | visible | [640, 492] | [629.2, 504.6] | 16.7 |
| Lshoulder | visible_proxy | [568, 604] | [574.0, 604.8] | 6.0 |
| Lelbow | visible_proxy | [515, 647] | [504.8, 641.1] | 11.7 |
| Lhand | visible_proxy | [577, 682] | [568.5, 682.3] | 8.5 |
| Lknee | visible_proxy | [550, 815] | [554.2, 813.0] | 4.6 |
| Rknee | visible_proxy | [657, 815] | [657.5, 807.2] | 7.8 |
| Lplant | visible_sole_proxy | [550, 969] | [556.6, 963.6] | 8.6 |
| Rplant | visible_sole_proxy | [696, 963] | [699.5, 957.1] | 6.9 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Lshoulder→Lelbow | 68.2 | 78.2 | 0.87 | 11.3 |
| Lelbow→Lhand | 71.2 | 75.8 | 0.94 | 3.4 |
| Lknee→Lplant | 154.0 | 150.6 | 1.02 | 0.9 |
| Rknee→Rplant | 153.1 | 155.7 | 0.98 | 0.9 |
| Lplant→Rplant | 146.1 | 143.1 | 1.02 | 0.2 |

原始觀測：[raw](../../../observations/raw/ASTRA-batch-A02.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
