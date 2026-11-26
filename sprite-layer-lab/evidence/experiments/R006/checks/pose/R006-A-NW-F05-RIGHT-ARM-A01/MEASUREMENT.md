# R006-A-NW-F05-RIGHT-ARM-A01 原圖圖像特徵比較

圖片SHA256：65f0603b5dda1bf7ab79fed360e2da88e44bfb050703d41bb41cc081688ba172

標點推導的幾何比較：**FAIL**；武器同軸：**REVIEW**。這不是自動骨架偵測。

| 圖像特徵 | 觀測xy | 預期xy | 差px |
| --- | --- | --- | --- |
| Rshoulder_proxy | [586, 523] | [555.8, 542.2] | 35.8 |
| Relbow_proxy | [545, 536] | [496.7, 488.9] | 67.5 |
| Rhand_center | [411, 487] | [414.8, 481.6] | 6.6 |
| guard_center | [396, 465] | [399.3, 467.7] | 4.3 |
| pommel_center | [438, 518] | [433.3, 498.3] | 20.3 |
| blade_tip | [233, 320] | [240.8, 325.1] | 9.3 |

## 透視縮短條件估計

假設生成圖保留原3D骨段方向。單張2D無法唯一恢復3D；衣甲與手塊是控制鏈代理，不是生物學骨長。區間只含標點誤差。

| 鏈 | q | 3D基準長 | 條件等效長 | 標點誤差區間 |
| --- | --- | --- | --- | --- |
| Rshoulder_proxy→Relbow_proxy | 0.838 | 0.310 | 0.168 | [0.08575081716136176, 0.24937045461702917] |
| Relbow_proxy→Rhand_center | 0.995 | 0.270 | 0.468 | [0.4057966709554714, 0.5304775244735527] |

## 武器剛性

{"status": "REVIEW", "angle_deg": 9.949485815019836, "uncertainty_interval_deg": [4.39599275418214, 15.502978875857531], "tolerance_deg": 10, "definition": "pommel->guard versus guard->tip, actual visible weapon features; not hand-centre->guard"}

被遮點維持未知；比較器REVIEW可能來自覆蓋不足，不能當作可見缺陷或通過。手別與腕姿另見原始視覺觀測。
