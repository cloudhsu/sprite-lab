# R003 逐步紀錄：用已接受後靴校準舉劍格

文件 ID：POSE-R003-WORKFLOW｜版本1.0｜2026-11-30｜狀態 SINGLE_TRIAL_IN_PROGRESS｜維護root。

流程：保留R002尺度跳動 → 原Astra最小改案 → 原座標B後靴／踝褲腳摘錄 → 導引預審發現雙鞋尖 → 摘錄先合白底 → 精確重審 → 原Luna單次試產 → 後靴／頭身／相鄰格比較。

|步驟|實際做法與證據|改善|仍不足／下一步|
|---|---|---|---|
|1|R002第一批2原圖，原Astra相鄰判讀停後4格|及早暴露跨格尺度，保留可用隨揮F06|F04→F05突然縮小；不靠縮放原圖修補|
|2|[contract](contract.json)：1次新F04，歷史R002 F04對照，B/F05和F06不動|只針對定位／尺度上下文，避免整組重畫|模型隨機未控制；1對歷史候選不能作因果成功率|
|3|prepare.py、inputs/source-index.json；摘錄窗(505,915,590,990)原座標85×75|B後靴輪廓可供尺度／位置對照|摘錄含踝部褲腳，不是語義mask、踝骨或人體比例真值|
|4|準備A01讀JSON換行正規化觸發hash不符；history/PREPARE-A01完整保留|斷在產圖前，改為bytes copy後來源全部相符|不把工具準備失敗當產圖失敗；當時0call|
|5|[預審A01](reviews/astra-preflight-A01.md)：BLOCKED_GUIDE_DOUBLE_TOE|在生成前抓到透明摘錄透出3D鞋尖|v1導引不放行；完整保留，避免拿錯版本|
|6|摘錄先合白底，再放原座標並重畫框；guides/F04-calibrated-v2.png|框內單一B圓靴尖，褲腳接回F04脛部|框外仍是3D動作參照，不是最終貼圖|
|7|[預審A02](reviews/astra-preflight-A02.md)：31bound檔相符、8guard測試通過|明確綁v2實際refs、1call／0retry，只開新job|核准只准試產，未認證結果；hold保持active|
|8|原Luna沿原會話執行精確wrapper|保存單次output_hint與原圖映射，不猜最新檔|待回圖檢查尺度及F04→F05→F06；未宣稱改善|

F05原圖的作者美術／掌指接受保持有效；新F04及完整動畫作者尚未驗收。每次回圖再追加原生檢查、AI覆核、決策與不足。

## 回圖、檢查與決策

1call／1raw／0retry；1254² RGBA alpha0..255，exact artifact映射與hash相符。父hold已byte-restored。原生四項檢查中edge-fringe有旗標，其餘無旗標。AI同座標後靴檢查見reviews/astra-results.md，新F04部分靠近但仍尺度／位置跳動；R002後四格繼續停用。

結束此單格路線；改R004一次完整SE圖集診斷，原B不覆蓋，F05新候選分列。完整動作與八方向仍未完成；不把AI判斷當作者驗收。
