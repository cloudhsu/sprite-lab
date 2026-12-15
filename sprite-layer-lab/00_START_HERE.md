# 八方向劍士分層精靈圖實驗

文件ID：DOC-ENTRY｜版本0.47｜2026-11-30｜維護root｜狀態layer研究暫緩／R051八向條件整合保留／已知缺陷保留／正式接受0｜美術接受使用者。

2026-11-30 使用者先轉 pose 研究，layer 為 PAUSED_BY_OWNER。[後續研究規劃](EXPERIMENT_PLAN.md#future-layer-20261130)已保留三方向：透明接縫殘端／尖角分案、拆層與縮放／生成策略、跨格接縫與輪廓一致性；均未開始，不新增 layer 生成或修圖。原話與恢復條件見[範圍紀錄](research/decisions/OWNER-20261130-LAYER-REST.md)。METHOD0.39、R051主版與R053局部候選不變，作者尚未驗收。

本次研究交付與新目錄重播入口：[DELIVERY_HANDOFF.md](DELIVERY_HANDOFF.md)。完整要求、25條覆蓋、48份凍結清單與64＋1檔新目錄重播均可追查；人物已知缺陷、未知及作者尚未驗收保留。

2026-11-28 R051：八方向64曝光整合，NE/NW沿既有政策、其餘六向原版保留；主動作一次745ms停F08、循環另列。原Astra全56姿勢6欄覆核，17格19欄明標缺，手別／左右靴／承重未認證，作者尚未驗收。[整包檢視](http://127.0.0.1:8765/viewer/#version=R051-INTEGRATED&direction=NW&frame=0&inspection=final) · [流程](research/experiments/R051/WORKFLOW.md) · [分項結果](research/experiments/R051/reviews/ART_MATRIX.md)。

2026-11-28 R050：NW完整8曝光，逐相位沿舊甲，只F07沿R049E；4–6層、37貼放，三底有序圖支持甲族與接合，原紫邊保留，作者尚未驗收。[完整NW候選](http://127.0.0.1:8765/viewer/#version=R050-POLICY&direction=NW&frame=0&inspection=final) · [流程](research/experiments/R050/WORKFLOW.md)。

2026-11-28 R049：NW/F07原甲856點核心原位抽層重播一致；跨袖座13點仍有尖角，再跨右臂前景片19點才消除。局部E三底有AI支持，作者尚未驗收；R050另立NW8來源政策。[流程](research/experiments/R049/WORKFLOW.md)。

2026-11-28 R048完成16代表格來源對照（12撤甲／4NA）及64格拓撲。NW/F07完整疊序露出手臂切甲，按契約停止NW8候選，方法0.34增加存留層遮擋門檻；作者尚未驗收。[失敗證據](research/experiments/R048/WORKFLOW.md)。

2026-11-28 R047零生成NE完整八格：逐相位保留原BODY甲，只撤冗餘新甲；甲緣一致與可見接合有AI支持，原紫邊等缺陷保留。8曝光／7不同影像，原745ms與F08重用F01不變。[完整方向對照](http://127.0.0.1:8765/viewer/#version=R047-SINGLE-SOURCE&direction=NE&frame=0&inspection=final) · [流程](research/experiments/R047/amendments/AM001-WORKFLOW-current.md)。

2026-11-28 R045／R046零生成：NE/F03雙銀弧分屬BODY舊甲與新頂層。原金屬核心2418點可抽層原位重播0差，改序247交疊點含1點alpha取整差；單格接合可留，但原鄰格仍雙圈，NE序列替換暫緩。[四階段與三格對照](http://127.0.0.1:8765/viewer/#version=R046-D&direction=NE&frame=1&inspection=final) · [流程](research/experiments/R046/WORKFLOW.md)。

2026-11-28 R044零生成：下弧紫邊實為袖座；99點RGB局部改善、alpha與mask外0差，仍有短灰紫帶。兩條三格一次播放只驗時長／內容。[候選對照](http://127.0.0.1:8765/viewer/#version=R044-RGB-B&direction=SE&frame=1&inspection=final) · [流程](research/experiments/R044/WORKFLOW.md)。

2026-11-28 R043同畫布單刃guide可重播，僅ref4參照bundle變更；一次工具請求被input審核以violence/400擋下，0回圖，品質與guide效果無觀測。額度已關0，暫緩新文章，原48篇保留。[輸入導引](http://127.0.0.1:8765/viewer/#version=R043-GUIDE&direction=SE&frame=0&inspection=final) · [流程](research/experiments/R043/WORKFLOW.md) · [統計](research/experiments/R043/STATISTICS.md)。

2026-11-28 R042實際1call：清底／原刃回放RGBA差0；新刀尖近原位，但刃根偏82px、2630顯著越界，完整來源退回，未裁短貼回。METHOD0.30採原層還原與原生檢查。[完整來源](http://127.0.0.1:8765/viewer/#version=R042-SOURCE&direction=SE&frame=0&inspection=final) · [流程](research/experiments/R042/WORKFLOW.md) · [統計](research/experiments/R042/STATISTICS.md)。

2026-11-28 R041零生成同預定SE/F03來源比較：舊中點刀寬25.660px、現行14.183px，固定網格13.600px；不同歷史生成／AA混雜，不判拆層因果或美術接受。METHOD0.29沿用。[新舊來源](http://127.0.0.1:8765/viewer/#version=R041-B&direction=SE&frame=0&inspection=R041-pair) · [流程](research/experiments/R041/WORKFLOW.md) · [量測表](research/experiments/R041/measurements/REPORT.md)。

2026-11-28 R040零生成：完整部件與成圖分開量刀身橫截面，本三格排序與固定相機網格不同；原人物未改，不直接判定補寬。METHOD0.29只採身份／截面／未知紀錄規則。[量測檢視](http://127.0.0.1:8765/viewer/#version=R040-WIDTH&direction=SE&frame=1&inspection=R040-component) · [流程](research/experiments/R040/WORKFLOW.md) · [量測表](research/experiments/R040/measurements/REPORT.md)。

2026-11-28 R039真實1call材質試驗：只換1988內區RGB，實改1987、外RGBA0／alpha0／6層重播0，但上下端接縫與斷亮紋遭Astra退回，原F02保留。METHOD0.28只採保護與匯出規則。[退回對照](http://127.0.0.1:8765/viewer/#version=R039-CANDIDATE&direction=SE&frame=0&inspection=R039-material) · [流程](research/experiments/R039/WORKFLOW.md) · [統計](research/experiments/R039/STATISTICS.md) · [L045日誌](devlogs/index.html)（草稿）。

2026-11-28 R038零生成三格單次對照完成：同F02/F04只換F03，7APNG／21解碼格，4來源clip精確重建；軟體實播與逐格判讀分列，B未見獨有斷接，共同風格差與1倍速感受UNKNOWN保留。METHOD0.27只採研究規則。[單次播放](http://127.0.0.1:8765/viewer/#version=R038-CANDIDATE&direction=SE&frame=0&inspection=final) · [流程](research/experiments/R038/WORKFLOW.md) · [統計](research/experiments/R038/STATISTICS.md)。

2026-11-28 R037零生成全身對照：共同座標、5層配方可重播，4078像素差異全在固定握持窗；Astra未見B獨有斷接，共用cap紫邊與筆觸落差保留。仍0正式格／動畫，下一輪核前後格連續性。[全身診斷](http://127.0.0.1:8765/viewer/?v=R037#version=R037-CANDIDATE&direction=SE&frame=0&inspection=R037-pair) · [流程](research/experiments/R037/WORKFLOW.md) · [L044日誌](devlogs/index.html)（草稿）。

2026-11-28 R036真實2call／2局部接觸窗：兩張有連續握持，A新增navy袖布接縫退回；B保留局部視覺候選，2定位點支持／2UNKNOWN。METHOD0.26採跨窗RGBA保護與可見接續分開驗；0正式人物／動畫。[原生與回貼](http://127.0.0.1:8765/viewer/?v=R036#version=R036-B&direction=SE&frame=0&inspection=R036-replace) · [流程](research/experiments/R036/WORKFLOW.md) · [統計](research/experiments/R036/STATISTICS.md)。

2026-11-28 R034因alpha255核心交集0停止；R035另立透明度控制，真重疊1732px／公式誤差0，人物三種核心分割皆造成接縫而退回。METHOD0.25採未知補集不能當後掌；0新產圖／人物／動畫，原整手基準保留。[同頁看分割對照](http://127.0.0.1:8765/viewer/?v=R035#version=R035-DIAG&direction=SE&frame=0&inspection=R035-compare) · [流程](research/experiments/R035/WORKFLOW.md) · [統計](research/experiments/R035/STATISTICS.md) · [L043日誌](devlogs/index.html)（草稿）。

2026-11-28 R033零產圖接觸排除：兩組原座標完整臂手＋劍，含誤差外框均未分離，2 UNKNOWN／0 contact PASS。四種完整層疊序供讀圖；0正式人物或動畫，舊判定不改。METHOD0.24保留。[同頁看兩種疊序](http://127.0.0.1:8765/viewer/?v=R033#version=R033-A&direction=SE&frame=0&inspection=R033-orders) · [流程](research/experiments/R033/WORKFLOW.md) · [統計](research/experiments/R033/STATISTICS.md)。

2026-11-28 R032零產圖校準：未標記導引兩個舊定義主點不可觀測；已知中心49.5486及PNG標記取回通過原換算。肩端面投影107採樣、可見0，僅限本格；可見下緣／交界64.91是另一對特徵，未套關節門檻。METHOD0.24加入量點同位性、座標慣例與獨立reject-only診斷分支；舊R030/R031 UNKNOWN不改，0新來源／人物／動畫。[導引校準](http://127.0.0.1:8765/viewer/?v=R032#version=R032-GUIDE&direction=SE&frame=0&inspection=R032-points) · [流程](research/experiments/R032/WORKFLOW.md) · [統計](research/experiments/R032/STATISTICS.md) · [L042日誌](devlogs/index.html)（草稿）。

2026-11-28 R031 同一192近景封包兩次新執行，2call／2raw：上臂投影56.30、55.27均UNKNOWN，四項袖根／肘位置通過，兩張右手閉握與腕掌連續有AI支持；0採用／試組／人物／動畫。歷史R030-B另列不改判，METHOD0.23保留。下一步先校準衣袖量點與3D中心是否同位，不追加產圖或放寬門檻；本輪日誌暫緩避免重複L041。[來源與標點](http://127.0.0.1:8765/viewer/?v=R031#version=R031-B&direction=SE&frame=0&inspection=R031-points) · [流程](research/experiments/R031/WORKFLOW.md) · [統計](research/experiments/R031/STATISTICS.md)。

2026-11-28 R030 新臂手來源 A／B 各 1call：A 上臂投影191.54 FAIL；固定192近景 B 為54.06，區間48.55–59.58跨原上限56.99，仍 UNKNOWN。B 袖根／肘位置通過，兩張右手閉握及腕掌連續性有 AI 支持；握軸不可觀測，0採用／新人物／動畫。METHOD仍0.23，下一輪先驗固定條件變異。[來源與標點](http://127.0.0.1:8765/viewer/?v=R030#version=R030-B&direction=SE&frame=0&inspection=R030-points) · [逐步流程](research/experiments/R030/WORKFLOW.md) · [統計](research/experiments/R030/STATISTICS.md) · [L041日誌](devlogs/index.html)（草稿）。

2026-11-28 R029全畫布A／固定352近景B各1call：A柄長／端帽位置UNKNOWN，B兩長度、必要位置與軸上界有支持，保留作後續來源候選。B柄長41.05對目標39.90、刃長186.28對186.21；仍0新人物／動畫／使用者接受。METHOD0.23採用原生canvas核對、可觀測性解讀及完整output_hint路徑追溯，近景政策未升通用預設。[來源與標點](http://127.0.0.1:8765/viewer/?v=R029#version=R029-B&direction=SE&frame=0&inspection=R029-points) · [流程](research/experiments/R029/WORKFLOW.md) · [統計](research/experiments/R029/STATISTICS.md) · [L040日誌](devlogs/index.html)（草稿）。

2026-11-27 R028明確端帽對照各1call，共2raw：A柄長與端帽位置FAIL，B名目誤差較近但估點區間跨門檻，仍UNKNOWN；刃長兩組代理區間通過，軸線3px未認證。沒有新人物／動畫，METHOD0.22保留、未採用新生產預設。完整結果先進研究紀錄，待和下一輪合評L040；原39篇日誌不更動。[R028來源與標點](http://127.0.0.1:8765/viewer/?v=R028#version=R028-B&direction=SE&frame=0&inspection=R028-points) · [流程](research/experiments/R028/WORKFLOW.md) · [統計](research/experiments/R028/STATISTICS.md)。

2026-11-27 R026／R027合計5call、5raw，四個來源組均未採用。R027完整臂手劍1call對連續臂手＋完整劍2call：右手形態支持不等於比例或接觸通過，三份來源皆尺度FAIL。METHOD0.22採用完整部件／角色適用性／組合前補核；0新人物／動畫。下一輪R028端帽導引假設未執行。[來源檢視](http://127.0.0.1:8765/viewer/?v=R027#version=R027-ARM_HAND&direction=SE&frame=0&inspection=R027-sources) · [逐步流程](research/experiments/R027/WORKFLOW.md) · [統計](research/experiments/R027/STATISTICS.md) · [第39篇日誌](devlogs/index.html)（草稿）。

2026-11-27 R025以全畫布A／事前704固定視窗V各1call，2raw皆退回；V三項可比長度仍FAIL，袖根／上臂／肩點平移UNKNOWN，兩張手別UNKNOWN。METHOD0.21採用固定逆映射與未知依賴處理，沒有新人物或動畫。[本輪來源對照](http://127.0.0.1:8765/viewer/?v=R025#version=R025-V&direction=SE&frame=0&inspection=R025-pair) · [逐步流程](research/experiments/R025/WORKFLOW.md) · [統計](research/experiments/R025/STATISTICS.md) · [第38篇日誌](devlogs/index.html)（草稿）。

2026-11-27 R023／R024各完成一對新控制／處理，共4call、4raw；主目標加入灰身體及握持參考縮半皆未產生可用來源，4張全退回。R024 D較新A接近但四項長度仍全超容差。METHOD0.20採用參考呈現紀錄與刃／柄比診斷，不宣稱提高生成成功率。[R023來源對照](http://127.0.0.1:8765/viewer/?v=R023-R024#version=R023-A&direction=SE&frame=0&inspection=R023-pair) · [R024來源對照](http://127.0.0.1:8765/viewer/?v=R023-R024#version=R024-D&direction=SE&frame=0&inspection=R024-pair) · [R024流程](research/experiments/R024/WORKFLOW.md) · [第37篇日誌](devlogs/index.html)。四個新入口沿用同一viewer，未產新人物／動畫；日誌是草稿。

2026-11-27 R022以同一SE/F03完整持劍臂，比較有無額外灰身體上下文：2call／2raw，B較接近但兩段臂鏈與柄長仍超目標60%以上，兩組均退回，0新正式人物。METHOD0.19採用量點語義、區間與來源先驗／實際執行證據的流程改善。 [A來源](http://127.0.0.1:8765/viewer/?v=R022-SOURCE-1#version=R022-A&direction=SE&frame=0&inspection=final) · [B來源](http://127.0.0.1:8765/viewer/?v=R022-SOURCE-1#version=R022-B&direction=SE&frame=0&inspection=R022-pair) · [逐步流程](research/experiments/R022/WORKFLOW.md) · [統計](research/experiments/R022/STATISTICS.md) · [第36篇日誌](devlogs/index.html)。兩個入口都在同一檢視器，raw清楚標為來源失敗，沒有新連播。

2026-11-27 R018～R021已完成肩甲遮罩與材質對照，6候選均保留原版A，另保留1個中間合成；METHOD0.18補病灶覆蓋／造型／配方身分檢查，沒有新人物修圖採用。[第35篇日誌](devlogs/index.html)記完整演化，失敗版本可在同一viewer選R018-B／R019-B／R020-B／R021-C查看。

2026-11-27 R017已完成四格警示定位與人工已知答案A/B/C試驗，METHOD0.17採用檢查解讀；人物原圖未修，B仍為實驗修法。[開啟R017診斷](http://127.0.0.1:8765/viewer/#version=R017-DIAG&direction=S&frame=1&inspection=R017-protection) · [本輪逐步紀錄](research/experiments/R017/WORKFLOW.md) · [第34篇日誌](devlogs/index.html)。

[開啟R016-V002統一網頁](http://127.0.0.1:8765/viewer/#version=R016-V002&direction=NE&frame=2&inspection=final)：六向加獨立肩甲覆袖根，W/SW16格byte保留；共64格，可逐格／連播，查看修正前、完整source、正式圖層、mask、線稿／色塊與3D。

[詳細流程與每次演化](research/experiments/R016/WORKFLOW.md) · [統計](research/experiments/R016/STATISTICS.md) · [改善與不足](research/experiments/R016/ASSESSMENT.md) · [原生圖集](research/experiments/R016/exports/R016-V002/atlas.json) · [文件治理](GOVERNANCE.md) · [全部流程HTML](http://127.0.0.1:8765/viewer/?view=workflow)。

64格重播與局部範圍、圖集／APNG、網頁已驗證。NE雙銀邊、NW墨線與既有R015其他解剖限制仍REVIEW；不以代理審查代替使用者接受。原圖、prompt、失敗、圖層與討論全保留。R016當輪方法為0.16，目前方法見[METHOD.md](METHOD.md)（現行0.39）；Skill未修改／未匯出。idle、move、dash、atk02/03、cast、hurt仍依[ACTION_PRODUCTION_PLAN](ACTION_PRODUCTION_PLAN.md)後續安排。

2026-11-23 檢視器更新：右側人物預設50%不透明度，可切換圖層透視查看遮住的部件，或按「100% 原圖」還原；左側動畫與原始素材不變。[變更與驗證紀錄](research/amendments/R016-A002/README.md)。

最新局部來源診斷：[R052](research/experiments/R052/WORKFLOW.md)。尖角／斜線兩因已分，沒有新增修圖候選；主八向仍R051，作者尚未驗收。

R053局部袖內帶候選：65點中央斜線減弱，兩端與尖角仍在，作者尚未驗收。[單格對照](http://127.0.0.1:8765/viewer/#version=R053-CANDIDATE&direction=S&frame=0&inspection=final) · [流程](research/experiments/R053/WORKFLOW.md)。主動畫仍R051。

2026-12-15 R054：原生畫布分片放回真實遮擋疊序，保留一個 S/F02 局部改善候選；主 R051 不換，作者尚未驗收。[A/B流程](research/experiments/R054/WORKFLOW.md) · [檢視](http://127.0.0.1:8765/viewer/#version=R054-CANDIDATE&direction=S&frame=1&inspection=final)。L057 為新草稿，Threads 參照 Muse 三段寫法。
