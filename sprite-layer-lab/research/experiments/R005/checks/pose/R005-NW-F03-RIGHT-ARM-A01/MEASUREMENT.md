# R005-NW-F03-RIGHT-ARM-A01 圖像觀測比較

資料ID：R005-NW-F03-RIGHT-ARM-A01｜來源SHA256：9b5f28a988f448b0850bc583494b91a1ff4723c8656cfe6eb2a373701665a293

既有比較器結果：**FAIL**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。

衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。

| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |
| --- | --- | --- | --- | --- |
| Rshoulder | visible_proxy | [708, 780] | [701.7, 552.4] | 227.6 |
| Relbow | visible_proxy | [792, 657] | [703.9, 458.9] | 216.8 |
| Rhand | visible | [719, 487] | [666.0, 408.8] | 94.5 |
| guard | visible | [727, 429] | [671.6, 393.0] | 66.0 |
| tip | visible | [850, 125] | [729.8, 230.7] | 160.1 |

| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |
| --- | --- | --- | --- | --- |
| Rshoulder→Relbow | 148.9 | 93.6 | 1.59 | 32.9 |
| Relbow→Rhand | 185.0 | 62.8 | 2.95 | 13.9 |
| Rhand→guard | 58.5 | 16.8 | 3.49 | 11.9 |
| guard→tip | 327.9 | 172.4 | 1.90 | 2.3 |

原始觀測：[raw](../../../observations/raw/ASTRA-batch-002.json)；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。
