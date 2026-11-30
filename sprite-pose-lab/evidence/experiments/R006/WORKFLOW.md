# R006 逐步紀錄：其餘六向完整圖集診斷

文件ID：POSE-R006-WORKFLOW｜版本1.0｜2026-11-30｜狀態 COMPLETED_DIAGNOSTIC_WITH_KNOWN_DEFECTS。

1. R005 N背面方向有保持、N6遮擋有錯，另凍結NE/E、S/SW、W/NW六向各1call、最多2並行；每向原3D相位與相機，B只外觀，仍是完整人物生成。
2. prepare_atlas_round.py bytecopy來源。NW舊輪沒有guides/Fxx/landmarks，準備停在產圖前，85檔保留history/PREPARE-A01；改從R014/model世界關節用原camera_project、相同origin/scale投NW，保存world與derived及projector hash。
3. 準備時R005仍active，原live hold存history/HOLD-BASELINE-A01；本輪baseline明定R005恢復後99aae，來源索引明列原快照，不把帶舊額度的live狀態當基線。
4. 原Astra238檔精確預審、8guard測試、實看六guide，root逐批只開當批2額度，原Luna每向1次。6raw均1254²RGBA，獨立job/output_hint/hash；0retry，無服務審核拒絕。
5. 第一批NE/E raw正確，root抽格CLI誤取glob首張E，NE9裁窗全取錯；原Astra逐像素抓到。後批暫停，錯exports/QC/producer完整保留history/EXTRACTION-A01/A02。改具名job＋GUI預期rawSHA，入口與viewer皆驗9raw像素／8selected來源，5標準unittest涵蓋E先建、NE不同像素與錯SHA。NE原圖不重產，新QC用A02，舊錯QC不計入NE品質分母。
6. 正確NE重審：後斜維持、F06臂比guide直、人物跨步較大；E2–4偏前斜。原Astra准S/SW。第二批S主斬的短露刃符合正面投影；SW劍向左而臉向右，F04劍也方向失配，停SW品質採用但保留診斷，准W/NW。
7. 最後W有可重現跨格：F05刃尖落F04、切片斷刃與銀碎片；持劍臂歸屬跨相位不一致。NW相位可辨，但F07到播放F08仍約28px垂直跳動。所有缺陷及UNKNOWN保留reviews，不靠移格、縮放或擦碎片過檢。
8. 每向9固定原生格（含空9）＋8選格、F08copyF01、APNG解碼像素與時長相符；8raw候選共32模式檢查，三底預覽保留。W4有stray-fragment、W5有edge-clip，另全部原生格都有edge-fringe旗標。源校驗和程式旗標不當藝術接受。
9. 六次額度完成後父hold byte-restored；layer始終paused。作者新增原話「SW的臉是往SE方向」綁R006-SW raw hash，方向層確認缺陷，逐格覆蓋未指定。另開R007頭方向參照試驗，不把此回饋倒寫為64格都已驗收。

改善：一次圖集可看完整相位、同頁8向；Astra在擴下一批前攔來源錯配。仍不足：W格界與持劍側、SW面向、N遮擋、NW位移、E視角、圖集相對guide放大與掌指未知。下一步按作者先試SW頭部方向上下文，W等留優先待辦。
