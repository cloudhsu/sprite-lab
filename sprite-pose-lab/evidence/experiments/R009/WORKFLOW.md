# R009：W 全線與身體遮擋線對照

文件 ID：POSE-R009-WORKFLOW｜版本 1.0｜日期 2026-12-02｜狀態 IN_PROGRESS／兩次有界試產｜維護 root｜覆核 原 Astra｜美術接受 使用者｜分類 內部研究。

```mermaid
flowchart LR
 a["1｜綁定作者W手別／遮擋／跨格回饋"]
 b["2｜原3D深度重播＋保留完整右臂劍"]
 c["3｜A全線／B只去BODY遮住筆畫"]
 d["4｜原Astra核精確導引及69個來源"]
 e["5｜root單次claim＋原Luna各1次builtin"]
 f["6｜原圖／具名切格／745ms播放"]
 g["7｜左右歸屬、遮擋、格界分別判讀"]
 h["8｜記結果與限制＋日誌＋同一網頁"]
 a --> b
 b --> c
 c --> d
 d --> e
 e --> f
 f --> g
 g --> h
```

## S01：原話與來源

沿用 [作者回饋](../../amendments/OWNER-W-OCCLUSION-20261202/REQUEST.md)及具名 W 圖集。F01／F07／原生 F08 近側袖連到握柄，F02 遠側遮擋異常；F05 刀尖跨 F04 另項記錄。原 R006 是歷史失敗，不拿它代替新 A。已接受 B 的美術狀態不轉移到本輪。

## S02：只改身體遮擋線

原 [`build_guides.py`](build_guides.py)保留原 A PNG 位元組，重新算出原線稿 footprint，與 A 的線色像素逐點一致。BODY／RIGHT 的 depth、IDs、front mask 用原 renderer 重播核對。對有 RIGHT 表面支援的筆畫用表面深度；BODY 有而 RIGHT 沒有表面的少量筆畫，用同一 3D 中心線深度只比較 BODY，避免與自己的表皮比較而錯判全遮。這是明列的近似，不認證掌指解剖。

B 僅把 1051 個 BODY 遮住的筆畫像素還原為同座標原體積底，沒有改身份、姿勢、相機、線色、起始線寬、格窗或餘裕。F02／03／05 的 guard-tip 原筆畫 138／128／98 像素全部保留。改善是導引不再把隱藏線蓋到身體前；尚不能說模型會因此改善。來源及每種筆畫的計數見 [guide-delta](checks/guide-delta.json)與 [source-index](inputs/source-index.json)。

## S03：恢復原角色與原工具

原 Astra 在原會話恢復，未另建 reviewer。Luna 的舊 TUI MCP 介面本次不在工具表，改用已安裝的 `codex exec resume`，指定原 UUID 01a1ec7e-b958-7c41-a61c-63f19eba1669；實際 `thread.started` 回同一 ID，requested gpt-6-luna。這是原角色恢復，不是新的 image API CLI executor。內建 image_gen 仍由原 Luna 呼叫，底層圖片模型未暴露，記 UNKNOWN。恢復健康檢查零產圖，見 [原始回覆及記錄](preflight/LUNA-RECOVERY-A01/verification.json)。

由 root 在每組前跑原型 guard 的具名驗證與原子 claim；原 Luna 只檢視該組兩張 refs、執行一次內建產圖，root 負責按此次精確 artifact 複製並核 metadata。此執行分工在 [candidate](contracts/candidate-v1.json)中明列並經原 Astra 核可，不宣稱仍使用已移除的 TUI 入口。所有新工作受原 active hold 加 hash 綁定的 pose-only allowance 限制，不恢復 layer。

## S04：預審與一次性輸出保護

原 Astra 獨立核 69 個 candidate 檔、A/B 實圖與像素差、兩份相同 prompt、精確 wrappers 及 8 項 guard unittest。其核可見 [approval](preflight/ASTRA-A01/approval.json)。root 另核原 hold bytes99aae，再裝兩個精確 job allowance；73 個 preflight 綁定檔，active 保留。A、B 各一次，零自動重試、零修補。claim 不是回圖成功，實際回圖另以 raw／metadata 計。

## S05～S08：執行及處置

兩組已各回一張1254² RGBA，root核原會話實際exec中的packet與該次tool output artifact後原樣收回，沒有按最新mtime猜來源。GUI metadata、actual-function-call.js、raw及worker結果均保留。原hold bytes99aae已復原，2calls／0retry見 [closeout](checks/generation-closeout.json)。

S05：兩圖固定418²切九窗，原生八格與第9格保留；8播放曝光F08copyF01，745ms once。既有exporter加明確job_id、guide_path及A/W、B/W輸出，六項標準unittest含同向雙job、錯hash/跨方向/路徑逃逸控制通過，防止同向A/B來源錯配。

S06：兩組64次機械mode檢查，17警示＝16 fringe＋A/F05 edgeclip。原Astra獨立核三底與F06有序相位，見 [追加覆核](reviews/astra-qc.md)；旗標不是藝術否決率。

S07：原Astra確認F01/nativeF08兩組錯接、B F02未改善，B F04新增刀角偏差；B F07近側空手改善，但遠手握柄UNKNOWN。兩圖F05刀尖主體在格內，F04側低alpha仍在，依原零越界未過。每項結果分列 [outcome](outcome.json)及 [statistics](statistics.json)，不把局部較好當整段成功。

S08：原八向V002保留，同一viewer新增ATLAS-W-A009／B009；B可與A同格左右看，原生／播放／全圖集／guide分開。P005另用本輪真實圖整理六張圖卡，文章及圖同層，來源與審查留publications。瀏覽器收據、日誌審查及C001／重播完成後以各自實際receipt為準，不拿產圖回傳當藝術接受。

新舊版與 A/B 沿用同一 viewer；所有原圖、失敗、提示詞、mask、圖層／部件參照、具名配方與檢查保留。完成後才能決定本輪的改善／不足及 P005 是否有新的可分享結果；各組只有一張，不能推出一般成功率。
