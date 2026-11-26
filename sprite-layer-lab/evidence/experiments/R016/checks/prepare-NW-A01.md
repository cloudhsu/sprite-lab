# NW導引準備的前置中止

2026-11-20｜root｜這不是產圖失敗，imagecall尚0。NW/F02完整BODY中未找到足夠的藍灰鋼甲核心，原assert在生成前中止。這可能是遠側遮擋、顏色門檻或像素不足，不能把沒有檢出當不存在，也不能刪掉其他灰塊充數。

改為保留EMPTY舊甲清理mask並記seed count0，其餘像素不刪；新source仍須按本向髮臉／torso遮擋看實圖。resume只準備NW未送出的導引與jobs，不改已建S/SE/N/NE/E提示詞及原封存R015。
