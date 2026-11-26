# R013逐步紀錄：新鞋楦導引與真實人物鞋圖

文件ID：DOC-R013-WORKFLOW｜版本：2｜日期：2026-11-19｜維護：root｜狀態：兩次回圖及局部重接完成，公開驗證中

使用者詢問「好了嗎」時，原案只有診斷而未修鞋。本輪才開始真正的新導引及產圖，沒有把前輪紀錄當完成修正。

| 步驟 | 實際工作 | 輸出／改善與不足 |
| --- | --- | --- |
| S01 | 回讀R012否決、F05 rig／mesh、原相機與採用ROI | 原兩個8頂點方靴沒有手性；保留腿與相機、圖層合成來源 |
| S02 | 以足前向／內側／向上建立一對非對稱鞋楦，沿原脛軸作shaft | 每鞋227頂點；內側鞋腰與拇趾側可對照；原生重投影627tile；只是導引不是最終人物 |
| S03 | root查出未送出的首稿TOP方向／標題反向、低解析鋸齒與面繞序風險，保存舊稿後修正 | [舊稿](history/guide-draft-v1)、[實際導引](guides/boot-pair-edit-target.png)；模型signedvolume正值、形狀平滑，不以色標證明鞋別 |
| S04 | 同一Astra實看無標記／多視角／全身後准許單張試產，凍結原位殘差 | [複核](reviews/ASTRA-asymmetric-boot-guide.md)；後鞋一固定x代理約+11.8成品px，未宣告同位置PASS |
| S05 | root凍結新prompt、三種參考角色、最多2次新呼叫；同一Luna執行1次 | [A01raw](attempts/R013-NW-F05-PAIRED-BOOTS-A01/raw.png)、[prompt](attempts/R013-NW-F05-PAIRED-BOOTS-A01/prompt.txt)；190.4秒真回圖，底層影像模型未知 |
| S06 | 重用固定tile反向映射／ROI替換，五正式2D層從新透明畫布合成 | [V001](composites/R013-V001/NW-F05.png)、[配方](composites/R013-V001/NW-F05.json)、[來源／重播](checks/R013-V001/clean-export-and-replay.json)；區外0、重播0、guide0、裁切旗標0 |
| S07 | root及同一Astra複查raw與成品、左右鞋／投影／接縫／深淺底；報舊代理、新guide及實際raw數值 | [圖像邊界／接縫列](checks/boot-boundary-and-seams-A01.json)；原始像素而非骨點／承重，審查完成後追加 |

補丁外的主斬／雙手不改。新圖只代表NW/F05這一格，沒有宣稱完整8格或8方向完成。每次來源／guide／prompt／最終分層與原失敗皆保留。呼叫回圖、技術可重播與人眼美術判斷分開。


## 最終兩步與實測結論

S08：A02僅採指定小腿區，前脛8→3px改善、後脛14→11px仍FAIL；原參考帶曾混入舊鞋面，產前更正後才耗用最後一call。

S09：依Astra確認的乾淨小腿來源逐列移貼6列，左側4px混合，重接原缺口；僅85像素改動，新增生成0次。V003在深淺底沒有雙輪廓／透明楔形，局部可用；高倍材質小痕與原投影殘差照留。

[V003成品](composites/R013-V003/NW-F05.png) · [來源片段座標](checks/R013-V003/source-strip-provenance.json) · [實圖複核](reviews/ASTRA-boots-V003-source-rejoin.md) · [統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md)。使用者未審新圖，尚未做完整連播。
