# 2D 精靈圖研究｜骨架引導整圖實驗

文件 ID：POSE-ENTRY-001｜版本 0.12｜2026-12-07｜狀態 全動作製作中／受擊八向與跑步接續試驗｜分類：內部研究｜維護 root｜美術接受：使用者。


最新：[受擊八向／新增東向](http://127.0.0.1:8767/viewer/#action=hurt&version=ATLAS-HURT-P038&direction=E&frame=F01) · [跑步兩來源接續失敗對照](http://127.0.0.1:8767/viewer/#action=move&version=ATLAS-MOVE-P037&direction=E&frame=F05) · [八向呼吸待機](http://127.0.0.1:8767/viewer/#action=idle&version=ATLAS-IDLE-D001&direction=NW&frame=F01) · [NW三段連續診斷](http://127.0.0.1:8767/viewer/#action=atk03&version=COMBO-ATK123-C030&direction=NW&frame=F01) · [產圖數量與耗時](http://127.0.0.1:8767/viewer/?timing=1) · [本輪逐步流程](research/production/MOTION-004-20261207/WORKFLOW.md)。

目前44/64槽有選用診斷來源，其中包含舊move/E、W失敗預覽，不是44段合格動畫。idle、atk01、dash、cast、hurt各八向，atk02/03各NW，move兩向歷史預覽；剩餘move六向與atk02/03各七向尚待製作，atk01/N遮擋、接段及定位亦待改善。R037完整八格只供失敗診斷，沒有替換move/E；[R039新上下文對照](http://127.0.0.1:8767/viewer/#action=move&version=ATLAS-MOVE-P039&direction=E&frame=F05)兩接點髮頂落差26/25降到12/11px，但後半仍略大、換腳UNKNOWN，未選用。P011受擊、P012跑步後，另新增P013–P017衝刺、施法、最低點量測、透明旗標與借用參照五篇，各一TXT＋六PNG；共17篇102圖，均本機草稿未發布；64段尚未完成，新圖與動畫作者尚未驗收。下文保留各階段歷史。
前一階段的 [R011可見狀態修正候選](research/experiments/R011/00_README.md)：原Astra分別三底確認原生W/F01與原生F08近側手空著、低刃分離，舊近手接柄錯誤消失；遠握仍未知；作者後續對此展示候選回饋「大致上看起來沒問題」，未逐格列接受項目，見[追加回饋](research/amendments/OWNER-R011-EXPAND-20261202/feedback.json)。檢視器選ATLAS-W-P011，可對歷史ATLAS-W-A010同格左右看，原生F08／播放copyF01分列。21px靴底影像變化與alpha殘留另記，不宣稱整段美術已過。

前輪 [R010身份參照對照](research/experiments/R010/00_README.md)兩圖仍換手且頭版改了服裝／劍；[R009去隱藏線對照](research/experiments/R009/00_README.md)也未修好。所有原圖保留，原八向ATLAS-V002不覆寫，P006將兩個R010 call與一個R011修復共3call／24相關格分開計。

R001[作者具名回饋](research/amendments/OWNER-R001-20261130/binding.json)：A、B兩張美術、姿勢、手指與手掌可接受；B持劍臂彎曲較符合骨架，A較直。選B原圖為SE/F05，先接[SE完整八曝光，再擴八方向atk01](research/experiments/R002/PLAN.md)。空手下垂可用；舊AI未採用是原骨架契約判斷，R001凍結資料保留。新格和完整動畫作者尚未驗收。

用途：骨架／姿勢引導完整人物及動作圖集。R001 已完成同一 SE/F05 的骨架／骨架加體積完整人物對照：原Luna各1次，共2張透明原圖；原Astra指出兩張都把空手臂改成下垂，均未採用。B刀尖只在這一對較接近目標。原圖、兩張殘邊旗標、未知手別／鞋別與實際收據都保留。

[方法](METHOD.md) · [實驗計畫](EXPERIMENT_PLAN.md) · [本系列日誌](devlogs/index.html) · [共用規範](../LAB_GOVERNANCE.md)

[同一研究檢視頁](http://127.0.0.1:8767/viewer/) · [R001契約](research/experiments/R001/contract.json) · [每步紀錄](research/experiments/R001/WORKFLOW.md)

[統計](research/experiments/R001/STATISTICS.md) · [結果與下一步](research/experiments/R001/ASSESSMENT.md) · [可讀流程網頁](viewer/workflows.html) · [P001草稿](devlogs/index.html)

[首輪交付與新目錄重播](research/deliveries/POSE-R001-20261130/README.md)：R001已凍結111檔，保留兩張原圖、失敗、檢查與版本演化；兩張診斷候選逐位元重播相符。

本輪只有兩個單格，不宣稱一般成功率或八方向動畫。當前美術／掌指接受依作者具名binding，不能把原AI未知當作者結論；連續動作仍未驗收。P001文圖已加入作者接受與B選擇，舊稿和六圖保留於製作紀錄history/OWNER-BINDING-A01；仍為草稿。R001額度已關閉、父hold復原；R002另按預審逐批開pose額度，layer研究仍暫緩。

本機頁未開時在此目錄執行 `python serve_viewer.py`，只服務本 Lab 的 127.0.0.1:8767；原 layer／video 服務保留。

## 目前完整動作進度

R002/R003獨立單格路線因尺度跳動停止；4個未呼叫工作明確關閉，未當模型失敗。改R004整段圖集診斷，SE、N已抽出完整8曝光，檢視器選ATLAS-V001。此序列F05是新候選，原B請選R001；作者接受不轉移。R006其餘六向逐批處理，實際已回傳方向以viewer catalog為準，沒有占位圖。

可切播放選格、原生切格、完整原圖集與3D底稿；F08原生漂移與播放copyF01可直接比。745ms非等速一次播放停F08，診斷loop另選。原生相位／遮擋、根點／地面、跨向一致性、程式旗標及未知均記錄，不宣稱遊戲成品已驗收。P002新增尺度失敗與導引雙鞋尖的實測日誌，仍為草稿。

## SW面向修正與初版八向交付

ATLAS-V001已有8向逐格／745ms連播，含已標示失敗；ATLAS-V002只將SW換成R008，其他7向沿用。作者指出SW臉朝SE後，R007方向頭參照＋R008全圖生成在本例將鼻線轉向左前，仍有F04刀角／F06手臂偏差，沒有貼頭合成。可選左側V001同格對照，切版本／方向保持相位；原生8、播放重用、完整圖集／底稿分開看。

[直接看SW新舊同格](http://127.0.0.1:8767/viewer/?r=R008#version=ATLAS-V002&direction=SW&frame=F05&inspection=selected&reference=baseline) · [初版8向統計](research/deliveries/POSE-ANIMATION-20261130/INITIAL_STATISTICS.md) · [後續研究](FOLLOWUP_RESEARCH.md)。P001～P004均為本機草稿，未自動發布。原B繼續保留，新F05及動畫接受不轉移；底層image model未暴露，記UNKNOWN。

## 全動作八向入口（2026-12-02規劃時快照）

[八動作八方向擴展計畫](ACTION_EXPANSION_PLAN.md)當時列64段覆蓋表：atk01八向已有可播診斷，其餘56段未製作。同一viewer可選動作，未製作不放佔位圖。作者對R011整體大致肯定；具體逐格接受未指定。先準備NW atk02／03接段、並行idle錨點，此段描述當時尚未產圖的狀態；目前以本文上方最新入口及action-production.json為準。

## 2026-12-15 R040：GPT 2.6 固定難格模型比較

原 Luna 完成 Sunburst／Flare 各六張1024透明原圖；同SE/F05與W/F01各三次，原Astra匿名覆核後揭盲。Sunburst在本兩案較近導引，Flare本批CLI較快；空手／關節／握持未知與視角缺陷保留，作者尚未驗收。這是12張單格重複候選，沒有增加動畫槽位。[同一網頁比較](http://127.0.0.1:8767/viewer/?models=R040&case=W-F01) · [結果與分母](research/experiments/R040/RESULTS.md) · [執行續記](research/experiments/R040/WORKFLOW-A02.md) · [P018草稿](devlogs/index.html)。舊R040 status.json與WORKFLOW描述授權前狀態，現況依outcome-A02.json及續記；凍結原件不回寫。
