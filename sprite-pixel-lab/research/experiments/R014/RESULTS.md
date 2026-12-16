# R014：縮格濾鏡

狀態：零產圖對照完成；所有本輪衍生圖作者尚未驗收。

本輪只觀察固定正面 raw 經指定後製因素產生的像素差異，沒有評定哪張比較好。三張來源分別為：已接受原 B、BOX 被否決的 R009 重產1、只有 BOX 相對偏好的 R013 B02；B02 raw 尚未驗收。所有重播／衍生圖均不自動繼承父圖接受。

## 數量及判準

- 0產圖呼叫、0新 raw；3張既有 raw。3張歷史對照重播，9張新後製候選，共12張 final。
- 三來源的既有 convert 與本輪 BOX 控制皆逐像素重播相同，才執行所有變體。幾何只從原 alpha128 bbox／uniform fit／origin 凍結一次。
- 機械檢查 12/12；共享 checker 4次呼叫，0次有旗標、0次錯誤。呼叫分母與逐檔模式分母分開；旗標原樣保留，不自動修掉。

| 來源 | 選項 | RGBA差異像素／16384 | 透明新增 | 透明移除 | 可見色數 |
| --- | --- | ---: | ---: | ---: | ---: |
| original-B | BOX | 0 | 0 | 0 | 31 |
| original-B | LANCZOS | 938 | 7 | 8 | 31 |
| original-B | HAMMING | 381 | 7 | 4 | 31 |
| original-B | BICUBIC | 675 | 8 | 5 | 31 |
| repeat-01 | BOX | 0 | 0 | 0 | 32 |
| repeat-01 | LANCZOS | 1004 | 2 | 12 | 32 |
| repeat-01 | HAMMING | 513 | 3 | 11 | 31 |
| repeat-01 | BICUBIC | 762 | 3 | 11 | 32 |
| preferred-B02 | BOX | 0 | 0 | 0 | 31 |
| preferred-B02 | LANCZOS | 1004 | 1 | 8 | 31 |
| preferred-B02 | HAMMING | 418 | 3 | 4 | 31 |
| preferred-B02 | BICUBIC | 737 | 2 | 5 | 31 |

## 改善、仍不足及下一步

改善的是可追溯的因素比較：同來源所有選項固定 bbox／尺寸／起點，保留原尺寸裁切、縮格RGBA、alpha、色盤、配方、差異mask、深淺1×/4×與6張原生顯示板。沒有手工修像素、分件重放、重畫或動畫逐格置中。
不足：三個來源內容不同且各僅一張，差異不是可靠性或美術成功率；色數與ROI變動不代表手、頭髮或鞋正確。固定ROI只是脈絡矩形，人物部位可能落出，不能當語意mask。生成造型差異仍在，後製不能保證解剖修正。
R017只有 SRGB_FLOAT／LINEAR_FLOAT 同精度配對可歸為色彩空間比較；PILLOW_BRIDGE／SRGB_FLOAT另記數值實作精度差。R018自適應色盤只由該圖可見色訓練，沒有語意部位保護；跨來源色盤重疊是集合統計。
下一步：作者在同來源比較1×與深淺底，分別判讀原B／否決案例／偏好B02的新選項；確認偏好後再設相鄰來源複驗，不能由程式差異自動選勝者或恢復已否決NEAREST／空白重畫。

## 入口

- [工作流程](WORKFLOW.md)
- [契約](contract.json)／[來源與工具hash](inputs.json)
- [統計及耗時](statistics.json)／[共享checker原始結果](checks/shared-qc.json)
- [檢視器接入提案](viewer-integration.json)

- [原生對照板 original-B-dark](boards/original-B-dark.png)
- [原生對照板 original-B-light](boards/original-B-light.png)
- [原生對照板 preferred-B02-dark](boards/preferred-B02-dark.png)
- [原生對照板 preferred-B02-light](boards/preferred-B02-light.png)
- [原生對照板 repeat-01-dark](boards/repeat-01-dark.png)
- [原生對照板 repeat-01-light](boards/repeat-01-light.png)
