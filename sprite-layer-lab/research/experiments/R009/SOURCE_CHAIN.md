# 從成品追回原始圖：最短路徑

文件ID：DOC-R009-SOURCES｜版本：1｜日期：2026-11-19｜分類：informative來源視圖

從[V002成品](composites/R009-V002/NW-F05.png)開啟[同名配方](composites/R009-V002/NW-F05.json)，每層source是正式裁圖，sha256校驗該裁圖，paste_xy是裁圖左上角在最終格的座標。裁圖不是重新生成，裁切矩形記在storage_crop_xyxy。

| 正式層 | 真正藝術來源 | 中間處理／資料權威 |
| --- | --- | --- |
| RIGHT-ARM＋劍 | [R006 A F05 RIGHT raw](../R006/attempts/R006-A-NW-F05-RIGHT-ARM-A01/raw.png) | [R008 V002配方](../R008/composites/R008-V002/NW-F05.json)，整層位移[16,36]；原完整手臂與劍保留 |
| BODY | [R008 BODY A01 raw](../R008/attempts/R008-NW-F05-BODY-A01/raw.png) | [全層等比校準](../R008/contracts/global-framing-calibration-v1.json)；清除手部補丁洞與雙靴ROI，再按固定矩形保存 |
| LEFT-HAND | [R008 A02手部raw](../R008/attempts/R008-NW-F05-LEFT-HAND-STYLE-A02/raw.png) | 原始BODY手部裁圖作編輯目標，固定採用區，再用同一BODY全層校準；不重新猜手別 |
| L-BOOT／R-BOOT | [R009 A02雙靴raw](attempts/R009-NW-F05-BOOT-STYLE-A02/raw.png) | [tile映射](contracts/boot-tile-layout-v1.json)，627→180反向縮放、固定ROI與8px頂緣替換混合；下方含透明完整替換清除舊角 |

V001採[A01雙靴raw](attempts/R009-NW-F05-BOOT-STYLE-A01/raw.png)，其餘來源相同。V001／V002各自保存獨立正式裁圖、alpha、mask、final、recipe與讀取log，沒有用新補丁覆寫舊版。

A02輸入是A01回圖與[位置點圖](inputs/sole-and-shin-position-guide.png)，不是把方形3D鞋整張貼到輸出。A01輸入是[舊靴目標](inputs/boot-edit-target.png)與[自然靴材質參考](inputs/organic-boot-material-reference.png)。每次實際參考順序／hash／prompt／工具事件／回圖模型資訊均在attempts同一工作資料夾；底層影像模型未知。

這條來源鏈證明每個像素採用哪一份藝術來源，不能證明該藝術的解剖或投影一定正確；本例兩次靴投影均未通過。座標權威仍是每版recipe，這份表不另訂座標。
