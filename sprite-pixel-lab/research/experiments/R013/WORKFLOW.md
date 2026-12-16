# 本階段逐步紀錄與方法評估

2026-12-16｜root整合｜範圍：正面診斷與參照內容比較；未擴方向。

| 步驟 | 實際做法與產物 | 改善／仍不足 |
| --- | --- | --- |
| 1 讀現況 | 讀AGENTS、治理、registry、pixel方法、最新作者報告；原B raw／BOX接受，R009重產1／BOX因頭髮、鞋子、手被否決 | 精確分開父圖、衍生圖與未判定raw；沒有新增美術判斷 |
| 2 先診斷 | R010固定9份來源，四個人工ROI回溯raw，產16張native crop與6板 | 看見raw已不同與BOX細線合併並存；非部件mask、非因果證明 |
| 3 更正診斷範圍 | R010 A02補回原B raw既有接受，A03澄清狀態碼不得多列HEAD | 原manifest／RESULTS／板保留，現行viewer與日誌用精確範圍 |
| 4 凍結對照 | 同原B提示詞，只換原角色圖或已接受B圖，每次1ref，各2張，固定BOX配方 | 參照同時包含風格／站姿／造型，沒有單獨分離風格效果 |
| 5 生成前環境失敗 | R011原Luna唯讀shell啟動被拒，按原停止條件0產圖結案；原hold復原 | 確認工具可見還不夠，須先驗worker讀檔通道；另驗cmd可讀 |
| 6 採使用者路由 | 使用者說API額度用完，沒有API用Luna技能；shared README與每輪contract記USER_REPORTED | API狀態未探測，不讀金鑰，本輪僅原Luna／內建路徑；模型名稱／seed未由工具回傳 |
| 7 第一張直接產圖 | R012原Luna依imagegen技能讀凍結source直接呼叫，1call／38.596秒 | raw條件符合；reader初版只識別inline，未識別原文讀入後執行 |
| 8 相容讀回 | 保留首次錯誤，原Astra核read-source bytes／store-load／唯一host事件／prompt/ref/alpha/artifact；相容器另修host command可為argv陣列 | 收回同一張d7f…c1c8，0影像重試；R012依原批次條件結案 |
| 9 宣告重用與剩餘樣本 | R013呼叫前凍結R012 A01 raw／gui SHA，核剩餘B01/A02/B02三新calls | 合併每種參照n=2，跨批次與重用明列，不把借用算新生成 |
| 10 原角色串行執行 | 原Astra核candidate-v2，root逐項claim，Luna以凍結direct-call原文直接內建產圖，前項收存成功才派後項 | 實際生成40.987／40.706／40.593秒，0retry；無worker Python產圖loader |
| 11 保存真實來源 | 每回合從dispatch transcript cursor檢查全部host生成事件、唯一call／terminal、真實prompt/ref SHA/透明/savedPath；保存raw、host、gui與script | 三新raw均逐位元等於原artifact；host generationId作追蹤，不冒充模型名 |
| 12 恢復hold | 三新項收存後原active hold整份位元恢復，checks/close.json讀回 | 不保留本輪可重複使用的allowance |
| 13 統一後製 | 先重播已接受BOX逐像素相同，再處理4raw：固定P1色盤、BOX、alpha128、無抖色／局改 | 4BOX機械PASS、4checker／16file-mode觀察0flag；不代藝術接受 |
| 14 區分接受範圍 | catalog按path＋SHA取判斷，只有明示同位元別名可沿用原接受 | 新輸出即使使用B參照也不繼承接受；本輪8個raw／BOX仍待作者 |
| 15 新圖尺寸與圖卡 | raw回圖原角色組1199×1312、B組1122×1402；viewer原比例，X009 A01板誤套正方形，A02改等比留白，A03釐清「回圖尺寸」及工具資訊用語 | raw／BOX不改；舊文圖snapshot與新receipt保留。整張RGBA不同不排除局部沿用 |
| 16 同頁與日誌 | R010四部位可切raw／BOX，native crop真尺寸與8×／12×；R013四個來源／階段選項。X008診斷、X009參照比較各一TXT＋6PNG | 保留原7篇作者文圖；兩新篇三平台未發布，文稿作者尚未驗收 |

本階段產圖總4次：R011=0，R012=1，R013=3；raw總4張、分析BOX4張。合計工具等待160.882秒，root規劃／工具調整／AI審查完整工時UNKNOWN。R010的22張診斷PNG和兩篇圖卡不算新的獨立角色或模型呼叫。

已完成：有來源對照的局部診斷、兩種參照各2張的實際圖、完整前置失敗／收存相容歷程、固定BOX／深淺預覽／座標、原Astra覆核及同頁比較。

未解：作者對新raw及BOX的接受、掌心與遮擋指節細節、模型／seed、輸出尺寸機制、孤立生成／取樣／色盤對不喜歡部位的影響、跨方向／動作一致性。

下一步：作者先分別看raw和BOX；若raw更接近而BOX弱化，固定raw試取樣／減色順序；若參照內容有可接受改善，另測整體加局部參照。先定正面流程，再按原規劃四向穩定後才八向。
