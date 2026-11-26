# R005-NW-F03-BODY-A01 圖像觀測比較

資料ID：R005-NW-F03-BODY-A01｜來源SHA256：30795bbe3665217b93df90a1e654a1afb3bf08310774aafd5ac16b1c6e0a0342

既有比較器結果：**FAIL**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| head | visible | [635, 494] | [629.2, 504.6] | 12.1 |
| Lshoulder | visible_proxy | [552, 647] | [574.0, 604.8] | 47.6 |
| Lelbow | visible | [475, 694] | [504.8, 641.1] | 60.7 |
| Lhand | visible | [559, 764] | [568.5, 682.3] | 82.3 |
| Lknee | visible_proxy | [500, 948] | [554.2, 813.0] | 145.5 |
| Rknee | visible_proxy | [698, 925] | [657.5, 807.2] | 124.6 |
| Lplant | visible_sole_proxy | [500, 1164] | [556.6, 963.6] | 208.3 |
| Rplant | visible_sole_proxy | [757, 1090] | [699.5, 957.1] | 144.8 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Lshoulder→Lelbow | 90.2 | 78.2 | 1.15 | 3.7 |
| Lelbow→Lhand | 109.3 | 75.8 | 1.44 | 7.0 |
| Lknee→Lplant | 216.0 | 150.6 | 1.43 | 0.9 |
| Rknee→Rplant | 175.2 | 155.7 | 1.13 | 4.0 |
| Lplant→Rplant | 267.4 | 143.1 | 1.87 | 13.5 |

原始觀測：[raw](../../../observations/raw/R005-NW-F03-BODY-A01-ASTRA.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
