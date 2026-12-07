# R005-NW-F05-RIGHT-ARM-A01 圖像觀測比較

資料ID：R005-NW-F05-RIGHT-ARM-A01｜來源SHA256：e7d57cc92aad59c939d89b25ab25218794d9ca22706541c1f9ae326690e45733

既有比較器結果：**FAIL**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| Rshoulder | visible_proxy | [658, 647] | [555.8, 542.2] | 146.4 |
| Relbow | visible_proxy | [599, 574] | [496.7, 488.9] | 133.1 |
| Rhand | visible | [451, 524] | [414.8, 481.6] | 55.8 |
| guard | visible | [411, 486] | [399.3, 467.7] | 21.7 |
| tip | visible | [210, 312] | [240.8, 325.1] | 33.5 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Rshoulder→Relbow | 93.9 | 79.6 | 1.18 | 9.0 |
| Relbow→Rhand | 156.2 | 82.3 | 1.90 | 13.6 |
| Rhand→guard | 55.2 | 20.8 | 2.66 | 1.6 |
| guard→tip | 265.9 | 213.2 | 1.25 | 1.1 |

原始觀測：[raw](../../../observations/raw/R005-NW-F05-RIGHT-ARM-A01-ASTRA.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
