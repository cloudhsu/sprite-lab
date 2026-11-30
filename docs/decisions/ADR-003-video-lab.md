# ADR-003：影片生成與抽幀研究獨立成 Lab

文件 ID：ADR-003｜版本 1.0｜2026-11-30｜狀態 ACCEPTED_ORGANIZATION_ONLY｜分類：內部工程｜維護 root｜來源：本次使用者要求。

決定：建立 sprite-video-lab，lab_id video、日誌前綴 V、大主題由 lab-registry.json 定義。研究關鍵幀控制影片，再從原片抽取可用精靈圖；方法仍 DRAFT_NOT_VALIDATED。跨方法效益比較放 comparisons，不變更既有 CMP001 或其他 Lab 的歷史證據。

關鍵幀、模型可取得資訊、實際 prompt、所有原片／失敗、PTS、解碼幀、mask、定位／選格配方、逐格時間、結果與檢查進正式紀錄。影片生成次數與影格數分開，原片順暢與 sprite 合格分開，AI 與作者接受分開。

新 Lab 不繞過既有 generation-hold、角色恢復與輸出目的地保護。影片執行角色尚未指定；不能自行將原 Luna 圖片角色改稱影片執行者。首輪僅建未凍結 R001 草案，0 次生成。

日誌沿用共用產生器，各 Lab 獨立一份 reader；video 從 V001 起，每篇 TXT＋六 PNG 同層，來源及審查另放 evidence。目前零篇，不為建立資料夾先寫虛構成果。研究流程頁另有一份統一入口，未執行階段明示未開始。

影響：根 registry、治理、總入口與結構圖加入 video；共用日誌工具的使用說明改為依系列輸出。既有 layer 文圖與投影必須保持位元組不變。8766 僅供新 Lab 本機服務；8765 舊 viewer 保留。
