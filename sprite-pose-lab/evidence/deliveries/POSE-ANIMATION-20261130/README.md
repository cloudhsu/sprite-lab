# Pose Lab：八向動作診斷與SW面向修正

文件ID：POSE-DELIVERY-20261130｜版本1.0｜狀態 DIAGNOSTIC／存在已知缺陷，新圖與動畫待作者驗收。

[直接看SW新舊同格](http://127.0.0.1:8767/viewer/?r=R008#version=ATLAS-V002&direction=SW&frame=F05&inspection=selected&reference=baseline) · [流程圖與逐步紀錄](http://127.0.0.1:8767/viewer/workflows.html) · [四篇未發布日誌](http://127.0.0.1:8767/devlogs/)。

## 交付範圍

|版本／輪次|內容與限制|
|---|---|
|R001 A／B|原SE/F05兩張；作者接受人物美術、自然姿勢與掌指，偏好B的持劍臂彎曲。原圖及凍結歷史不改，接受綁定另amendment|
|R002／R003|獨立新格3張後，F04尺度仍跳動；關閉4個未呼叫工作，不把它們算模型失敗|
|ATLAS-V001，R004～R006|8向各8曝光、64原生候選格；每向1圖集call，含W跨格、SW面向、N遮擋等失敗，並非八向可用成品|
|R007|1張SW頭方向參照；身份與方向有AI可見支持。頭不是sprite格，native matte旗標及晚做QC的不足保留|
|ATLAS-V002，R008|只新增1張SW圖集，頭參照供生成上下文，未貼頭。面向在本例改善；另外7向與缺陷沿V001，F04刀角和F06手臂偏差仍在|

所有動畫沿90/90/140/65/65/95/110/90ms，共745ms，單次停F08。播放F08逐位元重用F01；原生第8格另保留。重用不代表自然回站已通過。原圖、固定格窗、APNG及atlas／prompt／refs／hash／模型可取得資訊皆保存。

## 計數

- 初版八向：8次模型呼叫、8原圖集、64原生候選格、64曝光／56種選用來源、8動畫。260次有效共享模式檢查、67旗標；64格均有旗標，不能等同64格藝術失敗。NE錯來源的32次檢查另存、不入有效品質分母。
- SW修正：另2次呼叫＝1頭參照＋1SW圖集，8新原生格；頭不算第9個sprite格。其餘七向沒有重產。
- Pose累計模型回圖：15個原始影像產物＝5張獨立完整人物候選＋9張方向圖集＋1頭參照。9圖集有72原生格，加獨立5張共77候選單位，包含已知失敗；不是77次獨立生成。無自動重試。新格作者接受0；作者對舊SW有方向層缺陷確認1件，未指定逐格覆蓋。
- 模型requested role為gpt-6-luna；provider-returned及底層image model未暴露，記UNKNOWN。

完整初版統計見[INITIAL_STATISTICS.md](INITIAL_STATISTICS.md)及initial-eight-summary.json；修正另見SW_CONTEXT_STATISTICS.json。

## 已知品質限制

W/F05刃跨進F04且持劍臂歸屬不一致；N/F06把應遮住的刃畫成側掃；NW/F07到播放F08跳約28px；E/F02～F04偏前斜；NE隨揮臂較直；各向相對guide定位／大小仍需處理。新SW面向有改善，但F04刀角、F06臂外伸仍偏離。掌指細部、承重看不清時保留UNKNOWN；作者尚未驗收屬review狀態，另列。

## 重播及紀錄

root已執行標準unittest、各輪8項有界guard測試、每方向9原格來源像素核對、8曝光APNG解碼及實際瀏覽器連播／同格比較。這些只驗對應軟體及特定AI判讀，不代替美術接受。

凍結C001保存各輪完整正式資料及失敗。可在新目錄重播：

```powershell
python -X utf8 sprite-pose-lab/evidence/deliveries/POSE-ANIMATION-20261130/replay.py --output sprite-pose-lab/runtime/REPLAY-FRESH --rounds R002 R003 R004 R005 R006 R007 R008
```

重播核對凍結hash及所有導出PNG位元組；0模型呼叫，不聲稱重生同一張AI圖。模型seed未公開。R006切錯NE的整包錯版、準備失敗及修正前程式均保留history；不重產原圖掩蓋程式問題。

P001～P004各一TXT（FB＋3Threads）及六PNG同層，正式來源／審查在evidence；全部draft、未自動發布。Layer研究保持使用者暫緩，shared hold active且完成後恢復原位元組。後續見[FOLLOWUP_RESEARCH.md](../../../FOLLOWUP_RESEARCH.md)。
