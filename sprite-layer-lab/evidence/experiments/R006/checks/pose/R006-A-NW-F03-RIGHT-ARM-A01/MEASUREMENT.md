# R006-A-NW-F03-RIGHT-ARM-A01 原圖圖像特徵比較

圖片SHA256：f7f807501033ea685c78bf67cc0be2f1f20de9ff047315fd6cebf4072df1a9fe

標點推導的幾何比較：**FAIL**；武器同軸：**FAIL**。這不是自動骨架偵測。

| 圖像特徵 | 觀測xy | 預期xy | 差px |
| --- | --- | --- | --- |
| Rshoulder_proxy | [733, 676] | [701.7, 552.4] | 127.5 |
| Relbow_proxy | [741, 554] | [703.9, 458.9] | 102.1 |
| Rhand_center | [669, 441] | [666.0, 408.8] | 32.3 |
| guard_center | [668, 400] | [671.6, 393.0] | 7.9 |
| pommel_center | [661, 491] | [659.2, 427.8] | 63.2 |
| blade_tip | [747, 177] | [729.8, 230.7] | 56.4 |

## 透視縮短條件估計

假設生成圖保留原3D骨段方向。單張2D無法唯一恢復3D；衣甲與手塊是控制鏈代理，不是生物學骨長。區間只含標點誤差。

| 鏈 | q | 3D基準長 | 條件等效長 | 標點誤差區間 |
| --- | --- | --- | --- | --- |
| Rshoulder_proxy→Relbow_proxy | 0.986 | 0.310 | 0.405 | [0.34205462199634373, 0.467929328163938] |
| Relbow_proxy→Rhand_center | 0.760 | 0.270 | 0.576 | [0.4942375846048492, 0.6575667724584259] |

## 武器剛性

{"status": "FAIL", "angle_deg": 15.108499172201345, "uncertainty_interval_deg": [10.7570712183736, 19.45992712602909], "tolerance_deg": 10, "definition": "pommel->guard versus guard->tip, actual visible weapon features; not hand-centre->guard"}

被遮點維持未知；比較器REVIEW可能來自覆蓋不足，不能當作可見缺陷或通過。手別與腕姿另見原始視覺觀測。
