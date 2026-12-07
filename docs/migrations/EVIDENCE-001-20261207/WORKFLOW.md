# EVIDENCE-001：研究與技能蒸餾歸檔更正

文件ID：SPRITE-MIGRATION-EVIDENCE-001｜版本1.0｜2026-12-07｜狀態 IMPLEMENTED／整合驗證中｜維護 root｜範圍：目錄與消費者相容，非動畫／Skill效果驗證。

1. root讀治理、registry與實檔，基線f163445e。使用者要求移除各Lab evidence並集中；root誤把其中原始研究佐證也當蒸餾資料，做了不合用途的集中。before.json先記39,339檔／2,124,157,738 bytes，其中39,199 tracked；469既有文圖另保護，目錄含空scaffold另留directories-A01。
2. 五來源曾原位rename至根evidence/{lab}，尚未提交。原圖、prompt、配方與凍結清單未改。初次registry改寫漏了empty-series沒有entries，程式停止後補以缺省空串列；沒有刪資料或產圖。原角色Astra唯讀指出跨輪來源、守衛、重播與HTTP的相依風險。
3. 使用者澄清root evidence專供技能演化蒸餾，原始研究應在Lab。root承認誤判並更正：全部資料歸回Lab/research；操作紀錄亦移到本docs目錄。scope-correction-A01.json追加最終對照，before.json保留中途記載，不回寫。根evidence只保留原deliveries／distillations／manual-review與README；五舊Lab/evidence均無實體或junction。
4. registry新增research_root、evidence_scope政策；AGENTS、治理、ADR-004、入口與現行連結同步。凍結內容不換字。現行Python消費者以明確的舊路徑唯讀映射、Lab相對路徑與實體範圍分開處理；新產圖拒絕已不存在的literal參照和舊目的地，TUI先核身份／核可工作及資料包才寫lease。此輪真實產圖0次，原active hold逐位元不變。
5. 本機server保留8765／8766／8767，僅把舊/evidence虛擬URL映到同一Lab/research。核PID及命令後替換原背景程序；路由拒絕跨Lab、退目錄、Windows路徑、根外reparse以及目錄預設首頁的根外link。registry的research_root在resolver／validator／HTTP綁port前均須恰為該Lab/research，不能改指root/manual-review。
6. 逐檔與全部59份C001核對：清單有files、artifacts及直接list三種，初版verifier誤讀list／漏artifacts並有拼接NameError，經修正與標準unit補足後全部21,762項通過。完整移址39,339檔和469既有文圖相同，root蒸餾40＋1來源及16候選保留。4份正常演化治理／工具依SOURCES記載的Git版本核原blob，沒有改原hash或將新版本當舊證據。
7. 當前零生成重播入口tools/replay_layer_evidence.py讀凍結配方及正式圖層，R051八向64格＋R053一候選全部PNG bytes及RGBA相符。原凍結重播腳本與C001保留。stage曾因動態舊路徑讀不到資料出8463警示，修正artifact映射與amendment主體同一實體比較後，回到74輪／0警示；不重寫原事件。191＋51份MD讀頁與系列投影可刷新。
8. 使用者另要求更多Pose日誌。以原實測新增P013–P017五篇，每篇一TXT＋六PNG，同一reader17篇102圖；原Astra獨立看30卡、35公開檔及78來源引用，修三張圖說／混合來源標示後核可本機草稿。既有P001–P012作者文圖不改，所有發布狀態不改，新增文章未發布。新builder可對P011/P012逐位元重建檢查，不能覆寫作者修改。

| 消費者 | 搬前 | 最終狀態／驗證 | 證據 |
| --- | --- | --- | --- |
| 原始研究／失敗／checkpoint | Lab/evidence混用名稱 | Lab/research，39,339檔不改 | before、scope-correction、integrity-A03 |
| 根技能蒸餾 | 16待審候選、40＋1來源 | 留在root evidence，非原圖倉庫；舊版本按Git驗 | SOURCES原檔、完整性收據 |
| 原作者文圖與ledger | 469受保護文圖，layer已發10 | bytes與發布狀態保留 | integrity、series --check |
| stage／workflow | 74輪0警示；191／51MD | 原路徑讀取相容、實體範圍不放寬 | validation-A02、browser |
| 代表圖層重播 | 既有R051／R053結果 | 65PNG bytes／RGBA完全一致、0生成 | replay-A01 |
| Pose借用來源／A02 | 前半R037＋後半R039 | 兩raw與A02／QA可取，未改選用版 | browser-check |
| 新產圖守衛／hold | active，具名邊界 | literal ref／目的地／身份先核，0真實call | 63Pose unit、hold SHA |
| 本機HTTP | 僅各Lab | 舊URL唯讀相容、含index escape測試 | 13root unit、browser6案 |
| Pose日誌 | 12篇72圖 | 17篇102圖，5新草稿0發布 | POSE-EXPANSION-20261207/review-A01 |

未宣稱：64段動作已完成、作者已接受新動畫、正式Skill Eval或技能效益。原有尺度、換腳、掌指、承重等品質限制不因移址而結案。提交／遠端內容驗證另追加收據，未執行前不預寫成功。

重跑只讀檢查：`python -B -X utf8 tools/verify_evidence_migration.py`；新收據用--output指向不存在檔案。新圖文重建用tools/build_pose_story.py；原凍結資料不以新工具覆寫。
