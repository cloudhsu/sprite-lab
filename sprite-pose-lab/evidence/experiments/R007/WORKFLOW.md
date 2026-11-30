# R007 逐步工作紀錄

文件ID：POSE-R007-WORKFLOW｜版本1.0｜2026-11-30｜狀態 COMPLETE_DIRECTION_REFERENCE_SUPPORTED。

|步驟|做了什麼|改善／不足與下一步|
|---|---|---|
|1|作者確認V001 SW臉朝SE，綁原圖hash；逐格範圍未指定|新格接受0，方向層缺陷與逐格驗收分開|
|2|B頭crop650,530,815,682供身份，SW/F01 3D頭crop放大6x供相機|face-forward由既有world/camera_project投影，中心與SW landmark差<1e-6；箭頭在頭輪廓外|
|3|凍結1head call/0retry、有序refs/hash；8guard測試和原Astra21檔預審|只開頭參照job；原Luna一次raw1254²RGBA exactcopy，父hold byte-restored|
|4|原Astra檢鼻中線、遠近眼頰、耳顎頸與B身份|方向與身份可辨才允許準備R008；頭像作者尚未驗收，不是sprite候選格|
|5|頭raw綁R008第三ref，完整人物另生成|沒有貼頭／鏡像，R008另審一次額度，不能由頭對就推整段對|
|6|原生4模式與三底檢查保存NATIVE-A01|matte-residue有旗標，其他3模式無旗標；此QC晚於reference admission與R008使用，是流程不足，後續應先QC再允許當ref|

改善：頭本身可讀SW左前3/4，身份可辨。仍不足：新頭非作者接受、matte旗標須三底覆核；不保證帶動全身相位。下一輪R008使用精確raw/hash和角色分工文字，不把參照當最終部件。
