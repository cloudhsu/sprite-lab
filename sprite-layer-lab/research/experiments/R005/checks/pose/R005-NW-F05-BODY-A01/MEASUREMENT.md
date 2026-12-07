# R005-NW-F05-BODY-A01 圖像觀測比較

資料ID：R005-NW-F05-BODY-A01｜來源SHA256：0a6b8b105dfb35eef13b9f551f556abcc41ec91eb90d33e1af442cab0abb4cf2

既有比較器結果：**FAIL**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| head | visible | [527, 518] | [523.0, 494.0] | 24.3 |
| Lshoulder | visible_proxy | [510, 682] | [507.6, 612.3] | 69.7 |
| Lelbow | visible_proxy | [484, 746] | [491.2, 673.4] | 72.9 |
| Lhand | visible | [572, 845] | [557.7, 717.3] | 128.5 |
| Lknee | visible_proxy | [435, 856] | [461.8, 767.1] | 92.9 |
| Rknee | visible_proxy | [706, 976] | [621.4, 829.5] | 169.2 |
| Lplant | visible_sole_proxy | [389, 1058] | [431.0, 900.8] | 162.8 |
| Rplant | visible_sole_proxy | [804, 1188] | [699.5, 957.1] | 253.5 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Lshoulder→Lelbow | 69.1 | 63.3 | 1.09 | 7.1 |
| Lelbow→Lhand | 132.5 | 79.7 | 1.66 | 14.9 |
| Lknee→Lplant | 207.2 | 137.2 | 1.51 | 0.1 |
| Rknee→Rplant | 233.6 | 149.6 | 1.56 | 6.7 |
| Lplant→Rplant | 434.9 | 274.4 | 1.58 | 5.6 |

原始觀測：[raw](../../../observations/raw/ASTRA-batch-002.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
