# R014 NW八格的實際統計

文件ID：DOC-R014-STATISTICS｜版本：1｜日期：2026-11-20｜維護：root｜範圍：atk01/NW八個邏輯相位

| 類別 | 實際數值 | 分母／限制 |
| --- | --- | --- |
| 產圖工具 | 6次已執行呼叫，5張raw回圖，1次無圖 | 無圖是RIGHT近景input moderation violence，錯誤原文及request ID保留，未重送；不是6張成品 |
| 工具回圖率 | 5/6（83.3%） | 只代表有PNG，不代表人體或美術成功 |
| 生成耗時 | 1155.702秒 | 逐job elapsed相加，非總人工作業時長；實際費用未公開，留null |
| 最終邏輯格 | 8格，7份唯一最終PNG | F08明確重用F01；F05保留R013；新六相位並非六次獨立呼叫 |
| 合成演化 | V001至V007共7修訂 | 同一8格情境的修訂，不能灌成56個成功格 |
| 原分層初輪 | RIGHT atlas六格比例／肘形／肩甲FAIL | 零通過初輪RIGHT來源；BODY3格手別UNKNOWN。不是完整分層方法的一般失敗率 |
| 上下文介入 | FULL一次、keyedRIGHT一次，後者接近guide且保留完整來源 | FULL的待機遮擋與F06跨距不合，未直接當最終；LEFT細節另回圖一次 |
| 局部來源copy | 240/282殘紫點作RGB來源回貼，42點保留 | 未改輪廓alpha，未把刀身真邊緣當背景剃掉 |
| 原始／程式QC | technical-A01：29唯一raw/歷史合成，edge1、stray7、matte0、fringe28有旗標 | 這個截止只含當時V001–V004，不與最後8格混分母 |
| 最後8格QC | edge-clip0/8、stray0/8、matte0/8、region-fill0/8旗標；edge-fringe8/8旗標保留 | 7唯一PNG、8曝光，非全部程式檢查全過 |
| anchor-drift | 5/8被通用圖像底部代理旗標 | 前踏/抬腳/弓步改變可見底部重心；原數值不清掉，不以此推真骨盆；與固定pivot分項 |
| 地面／定位 | 後右鞋heel/sole圖像代理X/Y對F05差0；8格ground-proxy全395/395 | 該代理曾用於登錄，屬重測不是獨立解剖證明。世界原點投影不是所有腳同一Y |
| sequence-qc | 8/8有內容、edge_touch0，scaleCV=.0423，heightCV=.1938 | 未給限制的原工具只報數字，不把exit0當品質PASS；phase變化保留 |
| 原生逐格AI審查 | 同一Astra檢視8格與連續相位 | 非盲測，人類新圖審閱尚未進行；RIGHT6新姿勢手別UNKNOWN不列成功 |
| 人類使用者檢查 | 新R014審閱0格；缺陷數未測 | 不填0個人工缺陷；FB-057舊鞋否決留在R012，不移成新圖的已接受 |
| 動畫時長 | HTML/APNG宣告745ms，APNG逐格實讀總745ms | GIF格式10ms量化，不能把GIF說成精準745ms |
| 網頁實測 | 8張正式hash、44檢視圖、43來源連結、手機版無水平溢出、JS錯誤0 | 實際播放18次相位轉換，排程改良後兩循環750.3/747.5ms；非遊戲引擎效能 |
| 正式接受 | 0段使用者驗收完成 | 製作與可播放已完成，整段美術維持REVIEW |

[全部call來源與prompt比對](checks/final-call-provenance.json) · [歷史QC原始輸出](checks/technical-A01/report.json) · [最後8格QC](checks/selected-V007-A01/report.json) · [瀏覽器實測](checks/browser-NW-eight-A03.json)。底層影像模型未公開；Luna是請求的執行代理，不能當影像模型名。本輪多因素逐步修復，沒有受控A/B因果比較或8方向成功率。
