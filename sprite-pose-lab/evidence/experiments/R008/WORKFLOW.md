# R008 逐步工作紀錄

文件ID：POSE-R008-WORKFLOW｜版本1.0｜2026-11-30｜狀態 COMPLETE_SW_FACING_IMPROVED_WITH_POSE_DEVIATIONS。

|步驟|做了什麼|改善／不足與下一步|
|---|---|---|
|1|R007方向／身份門檻獲原Astra支持後，才備本輪|原2-ref底稿完整留history/BASE-PACKET-A01；另加新頭精確raw/GUI/review/ownerfeedback|
|2|三refs分工：B服裝比例、SW完整pose/camera、新頭管方向|prompt禁止只眼向左、大頭僵貼或鏡像手腳；成品整張人物重新生成|
|3|3-ref guard與8標準測試；原Astra45檔精確預審|1atlas call/0retry；原Luna exact raw1254²RGBA，無手動合成，父hold byte-restored|
|4|具名job＋GUI rawSHA、9固定窗／8selected來源驗證、APNG解碼|V002只換SW，其他7向沿V001及原缺陷；F08copyF01/745ms once，原8保留|
|5|原Astra同格比較V001/V002與全8原格|新鼻線朝左前、F05頭／劍／踩步同向，身份與頭大小可辨；F06較近正面但未回SE|
|6|逐項查仍不足|F04 guide刀左上，新舊皆右上；F06臂較直／握點外伸；人物比guide大；掌指側別與承重UNKNOWN|
|7|8raw格32模式和三底；source/cell/animation分開|8格仍有edge-fringe旗標；alpha≥128最近界F03 top9px/F05 left10px，未見跨格；raw8和F01主要上下界接近但像素不同|

本次與R006SW相同1254²、418格、整張生成；契約comparison_limits[0]沿用早期單格→圖集的解析度差異，結案不套本輪。以changed_context（新頭ref＋分工文字）為準，並保留隨機與模型未知變異；n=1不推一般因果。新SW、頭像與動畫作者尚未驗收。
