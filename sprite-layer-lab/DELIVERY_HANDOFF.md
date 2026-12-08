# 分圖層研究交付與重播入口

2026-12-08 續做：[八向站姿與西北向透明殘像](research/deliveries/LAYER-STANCE-20261208/README.md)。首尾 8 對相同，已定位 NW 原圖保留層的低透明度殘像；未新增動作，作者尚未驗收。

2026-12-08 補充：[Layer 袖面接縫與南向連播交接](research/deliveries/LAYER-CLOSEOUT-20261208/README.md)。本輪只做既有來源診斷與重播，未更換主版，作者尚未驗收。

文件ID：LAYER-RESEARCH-HANDOFF｜版本1.0｜2026-11-28｜研究交付基準｜方法0.39｜作者尚未驗收人物美術。

本次工作已形成可追溯的方法、對照結果、八方向驗證與日誌。交付依據為[原完整要求](research/deliveries/GOAL-AUDIT-20261128/REQUEST.md)及[25條覆蓋表](research/deliveries/GOAL-AUDIT-20261128/checks/requirements.json)。底層產圖模型名稱未由來源工具提供，仍記UNKNOWN；既有Luna/Astra角色與active generation-hold保留。

## 直接檢視

- [八方向主整合版](http://127.0.0.1:8765/viewer/#version=R051-INTEGRATED&direction=NW&frame=0&inspection=final)：每向8曝光、7不同內容，64曝光／56姿勢；主攻擊745ms只播一次，診斷循環另選。
- [S/F02局部65點候選](http://127.0.0.1:8765/viewer/#version=R053-CANDIDATE&direction=S&frame=0&inspection=final)與[相同鄰格三相位對照](http://127.0.0.1:8765/viewer/#version=R053-CANDIDATE-3PHASE&direction=S&frame=0&inspection=final)：中央斜線減弱，兩端及尖角保留，未替換主版南向。
- [同一份日誌閱讀頁](http://127.0.0.1:8765/devlogs/index.html)：L001–L055，55篇／330張PNG；6篇雙平台已發布、49草稿。文章與六圖同層，來源／審查另放evidence。
- [同一份流程閱讀頁](http://127.0.0.1:8765/viewer/workflows.html#method-GOAL-DELIVERY)：方法、各輪流程與本交付覆蓋；沒有另建逐版網站。

本機站未啟動時，在sprite-layer-lab目錄執行 `./start-viewer.ps1 -Port 8765`；已啟動時直接使用上述入口。

## 已有證據的成果與範圍

| 交付 | 可直接追查的證據 | 不能據此宣稱 |
| --- | --- | --- |
| 分組對照 | [R006初輪](research/experiments/R006/ASSESSMENT.md)、[R027](research/experiments/R027/STATISTICS.md)：完整臂手劍1call，臂手與劍分開2call，兩組皆退回 | 普遍最優分組／成功率或成本節省已知；R027另有scope/ref共變限制 |
| 條件圖層與疊序改善 | [R049](research/experiments/R049/WORKFLOW.md)原位抽層後分開跨袖座／前景；[R050](research/experiments/R050/WORKFLOW.md)完整NW逐相位政策 | 每格固定層數或每方向同一層序 |
| 透明交界的因果與局部改善 | [R052](research/experiments/R052/WORKFLOW.md)18診斷追兩種主要成因；[R053](research/experiments/R053/ASSESSMENT.md)唯一65點候選，內等父、外0差 | 整袖、整格、完整S八格已因這65點修好 |
| 八方向驗證結果 | [R051統計](research/experiments/R051/STATISTICS.md)、[56姿勢分項表](research/experiments/R051/reviews/ART_MATRIX.md)、[瀏覽器收據](research/experiments/R051/checks/viewer-browser.json) | 六向原版48曝光算新改善；程式播放算GPU錄影或主觀一倍速接受 |
| 來源與重播 | [795份來源索引](research/experiments/R051/inputs/source-index.json)、[168檔重播](research/experiments/R051/checks/replay.json)、[本次新目錄64＋1檔重播](research/deliveries/GOAL-AUDIT-20261128/checks/portable-replay.json) | 再呼叫同一prompt會得到相同AI原圖 |
| 演化、失敗與日誌 | [evolution.jsonl](evolution.jsonl)、各輪WORKFLOW／C001、[L055製作與審查](research/publications/DEVLOG-20261128-R052-R053/WORKFLOW.md)、[交付覆蓋審查](research/deliveries/GOAL-AUDIT-20261128/reviews/astra-coverage.json) | 已正式匯出／採用Skill，或已對外發布草稿 |

NE沿R047、NW沿R050，其餘六向保留原R016。完整部件父件、全部實際圖層、mask、座標、順序、prompt、raw、失敗及原審查都保留；當年的錯誤判斷以追加更正呈現，沒有重寫成通過。

## 從保留圖層重新輸出

在repo的sprite-layer-lab目錄執行。每次使用新runtime/REPLAY-*目錄；正式來源與既有成果維持原值。

```powershell
# 主整合版八方向64格：驗每格PNG hash、原時長及0直接guide讀取。
./evidence/deliveries/GOAL-AUDIT-20261128/reproduce-main.ps1

# 單格局部候選：使用既有正式來源守門及新透明畫布。
python tools/export_locked_frame.py --recipe evidence/experiments/R053/composites/CANDIDATE.json --output runtime/REPLAY-MY-SINGLE/R053-S-F02.png --read-log runtime/REPLAY-MY-SINGLE/readlog.json
```

八方向腳本沿凍結manifest引用既有[export_locked_frame.py](tools/export_locked_frame.py)，沒有另建合成引擎；可開每格readlog查看實際輸入與SHA。原生PNG在1254畫布，圖集／APNG另保留於R051；本次執行在新目錄重播64主格及1張R053，65個檔案hash全同，不計成65新候選。最新[實測環境](research/deliveries/GOAL-AUDIT-20261128/checks/environment.json)為Python3.14.6、Pillow12.3.0；NumPy2.5.1／SciPy1.18.0供相關分析。這是本次觀測環境與逐位元結果，不保證不同PNG封裝環境位元組相同。

各輪verify_and_freeze.py保護已凍結資料，不用來覆寫舊checkpoint；日後重播用以上新輸出路徑，原驗證、失敗及凍結清單仍留在evidence。

## 品質與接受仍分開

R051的56姿勢×6欄共有17個獨特方向格、19欄明標可見問題；這不是全部缺陷數。可見握拳、靴子畫面位置、固定地面線都不等於手別／左右鞋／實際承重認證。被遮臂／握持／刃面與掌指細節不足保留未知；一倍速主觀閃色尚未驗證，作者尚未驗收。歷史使用者否決仍保留，不和目前候選未審閱混用。

R053只保留一個局部候選：中央斜線減弱，兩端殘線更孤立、腋下尖角原樣；512全身差異很小。540582保留點已知有袖座alpha1，其餘殘端僅知靠甲／墨邊，供色責任待查。這些都是後續研究與美術驗收的具體入口，不是本包被隱藏的通過條件。

## 後續研究及Skill交接

後續可先查殘線端點的實際供色／遮擋，再獨立比較native分片方式；尖角另案。改善擴方向時重新確認每相位來源／層序，不複製65點mask。手腳解剖獨立試驗依registry歸anatomy，骨架整圖歸pose，跨方法結論歸comparisons。idle/move/dash/atk02/03/cast/hurt依[action-catalog](action-catalog.json)與[ACTION_PRODUCTION_PLAN](ACTION_PRODUCTION_PLAN.md)的既有門檻後續安排。

供日後優化Skill的研究來源已在repo，依Git版本與檔案hash引用原件。[48份凍結清單核對](research/deliveries/GOAL-AUDIT-20261128/checks/frozen-inventories.json)涵蓋19,001條凍結檔案紀錄及195份權威快照，沒有差異；它們不是獨立美術樣本數。R000／R003–007等早期資料依當時Git、manifest及摘要追溯，不冒稱有同格式C001或完整逐字聊天。

正式Skill證據包的匯出／接收／採用仍依後續治理處理，本次未修改Skill。研究來源版本333811d已遠端讀回261個變更檔；此交付核對與說明的最後提交，由root完成Astra覆核及遠端讀回後才回報完成。新增這份重播／覆蓋入口沒有新研究發現，不另湊L056。

```mermaid
flowchart TD
A["原完整要求／25條覆蓋"] --> B["METHOD0.39／代表性對照"]
B --> C["八向64曝光／56姿勢驗證"]
C --> D["新目錄64＋1逐檔重播一致"]
D --> E["48凍結清單／19001條＋195快照"]
E --> F["55篇330圖／同一reader"]
F --> G["缺陷與未知另列／作者尚未驗收"]
G --> H["原Astra覆核／root遠端讀回"]
```

## 2026-12-07：研究目錄名稱與當前重播入口

原始研究現在在本 Lab 的 research/，根目錄 evidence 僅供技能蒸餾。凍結的 reproduce-main.ps1 保留當時命令與 hash，不回寫；目前由倉庫根執行 `python -B -X utf8 tools/replay_layer_evidence.py --output sprite-layer-lab/runtime/REPLAY-新名稱 --receipt docs/migrations/EVIDENCE-001-20261207/新名稱.json`，只用既有正式圖層重播R051八向64格及R053一候選，不產新圖、不寫C001。輸出與receipt都須新位置。
