# R005 正式人物試產：逐步工作流程

文件ID：DOC-R005-WORKFLOW｜版本：持續工作紀錄｜狀態：IN_PROGRESS

本輪只試NW F03「過頭」與F05「主斬」兩個非相鄰關鍵格。完整8格連續性及其他方向未測。資料來源為凍結契約、實際事件與原始產物。

```mermaid
flowchart LR
  s1["1｜凍結試產契約"]
  s2["2｜準備3D導引"]
  s3["3｜產正式2D圖層"]
  s4["4｜實際像素觀測"]
  s5["5｜骨架/解剖比較"]
  s6["6｜整層登錄/合成"]
  s7["7｜視覺與QC檢查"]
  s8["8｜分步改善評估"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
  s5 --> s6
  s6 --> s7
  s7 --> s8
  s5 -.-> s3
```

## 目前狀態

| 步驟 | 工作 | 實際狀態 |
| --- | --- | --- |
| S01 | 凍結試驗契約 | 完成 |
| S02 | 準備3D導引與預期控制點 | 完成 |
| S03 | Luna產正式2D來源 | 初輪4/4；策略修正2/2；新人工回饋修正1張 |
| S04 | 從實際圖片獨立觀測 | 已保存7個case觀測 |
| S05 | 比較姿勢、投影長度與解剖 | 已輸出6份比較 |
| S06 | 整層對齊與深度合成 | 已保存7個合成配方 |
| S07 | 逐格視覺與機械檢查 | 已保存技術QC；網頁檢查見checks |
| S08 | 分步結論與後續決策 | 有評估記錄 |

## S01 凍結試驗契約

**輸入**：使用者需求、METHOD0.11、R004V05、ART_BRIEF

**操作**：選NW F03/F05；凍結風格、相機、輸出尺寸、四次呼叫與門檻

**輸出**：contracts/formal-trial-v1.json、來源快照

**實際狀態**：完成

**改善/成果**：固定兩個困難相位、3D導引、相機、原始觀測與比較門檻，實際事件可追到各attempt。

**不足/未測**：兩格小樣本不驗證八方向或連續動作；初始規範未把空左手的獨立手別與腕掌證據列清楚。

- 證據：[contracts/formal-trial-v1.json](contracts/formal-trial-v1.json)

- 證據：[workflow-events.jsonl](workflow-events.jsonl)

## S02 準備3D導引與預期控制點

**輸入**：同一3D動作的完整BODY/R_ARM、全圖線稿和相機

**操作**：按固定512→1254整張映射製作導引，不逐部件自動fit

**輸出**：inputs、guides、guide-map.json

**實際狀態**：完成

**改善/成果**：以同一真3D人體、固定長度控制鏈與深度投影提供色塊、線稿和完整部件，保留正確遮擋。

**不足/未測**：簡化3D手塊沒有手指與腕掌關節，控制鏈長度固定不保證拇指手別、腕姿或完整人體工學；2D生成也沒有硬姿勢條件介面。

- 證據：[contracts/guide-map.json](contracts/guide-map.json)

- 證據：[guides/F03/color-shading.png](guides/F03/color-shading.png)

- 證據：[guides/F05/complete-body.png](guides/F05/complete-body.png)

## S03 Luna產正式2D來源

**輸入**：每工作固定prompt、有序參考與hash

**操作**：沿用既有Luna session，逐次一張raw；不自動後製

**輸出**：四個attempt的prompt/request/events/raw/response

**實際狀態**：初輪4/4；策略修正2/2；新人工回饋修正1張

**改善/成果**：首輪4張、F03策略修正2張及新人工回饋局部修正1張全部保留。3D作編輯目標加裁切風格參考，F03的原圖位置漂移大幅縮小。

**不足/未測**：F03改善伴隨缺左護臂與刃柄折角；提示詞仍不能保證部件尺寸/解剖。策略組合變更不能單獨歸因某一句話。

- 證據：[contracts/targeted-edits-v2.json](contracts/targeted-edits-v2.json)

- 證據：[contracts/owner-left-hand-repair-v1.json](contracts/owner-left-hand-repair-v1.json)

- 證據：[attempts/R005-NW-F05-BODY-A02/prompt.txt](attempts/R005-NW-F05-BODY-A02/prompt.txt)

## S04 從實際圖片獨立觀測

**輸入**：未改raw、caseID、hash、尺寸和點定義

**操作**：Astra標實際可見點/鏈/握持，遮住或不確定留unknown；不供expected座標

**輸出**：observations原始回覆與derived JSON

**實際狀態**：已保存7個case觀測

**改善/成果**：實際raw像素由沿用Astra標點，帶信心、估點誤差與不可見狀態，綁定圖片SHA；服裝/鞋底代理未冒充真骨關節。

**不足/未測**：不是自動骨架偵測，也不是嚴格盲測。原審查漏看空手拇指/虎口與腕姿，後由使用者補出。

- 證據：[observations/raw/ASTRA-batch-A02.json](observations/raw/ASTRA-batch-A02.json)

- 證據：[observations/raw/OWNER-F05-supplement-ASTRA.json](observations/raw/OWNER-F05-supplement-ASTRA.json)

- 證據：[reviews/OWNER-F05-FREE-HAND-001.md](reviews/OWNER-F05-FREE-HAND-001.md)

## S05 比較姿勢、投影長度與解剖

**輸入**：相同image綁定的expected/observed

**操作**：用既有guide3d_pose_compare及源圖檢查，保留FAIL/REVIEW及overlay

**輸出**：checks與reviews

**實際狀態**：已輸出6份比較

**改善/成果**：原圖比較與整層對位分開。F03 BODY最大直接/代理位置差由208.28px降至16.65px；ARM由227.64px降至31.51px。武器另用實際柄尾、護手、劍尖確認折角。

**不足/未測**：這些最大值含圖像代理、不是骨關節精度。修正BODY僅REVIEW，ARM仍FAIL；幾何位置、手別與腕姿不能相互替代。R005補充武器量測不是回寫原凍結判準。

- 證據：[checks/pose/R005-NW-F03-BODY-A02/MEASUREMENT.md](checks/pose/R005-NW-F03-BODY-A02/MEASUREMENT.md)

- 證據：[checks/pose/R005-NW-F03-RIGHT-ARM-A02/MEASUREMENT.md](checks/pose/R005-NW-F03-RIGHT-ARM-A02/MEASUREMENT.md)

- 證據：[observations/raw/weapon-axis-supplement.json](observations/raw/weapon-axis-supplement.json)

## S06 整層對齊與深度合成

**輸入**：原BODY/完整ARM、觀測錨點及方向深度

**操作**：只做可記錄的整層平移；不縮短刀/換手/逐關節fit；NW先手劍後BODY

**輸出**：所有實際圖層/alpha/recipe/unoccluded/composite

**實際狀態**：已保存7個合成配方

**改善/成果**：整層肩甲附接對位改善原先從腰部冒出的手臂；來源與變換分開保存，六張早期合成和V004局部三層可逐像素重組。

**不足/未測**：附接錨點是肩甲圖像特徵；平移無法修好錯手、部件比例或劍軸。F03與F05體型不一致，不能當八格連續動畫。

- 證據：[contracts/registration-v1.json](contracts/registration-v1.json)

- 證據：[checks/recomposition.json](checks/recomposition.json)

- 證據：[composites/R005-V004/NW-F05.json](composites/R005-V004/NW-F05.json)

## S07 逐格視覺與機械檢查

**輸入**：兩格來源/最終/色塊/線稿/比較overlay

**操作**：查持劍、腳、握持、遮擋與邊界；同一網頁展示全部中間產物

**輸出**：review與QC日誌、viewer版本

**實際狀態**：已保存技術QC；網頁檢查見checks

**改善/成果**：完成V004局部重畫與區外像素不變驗證，但Astra所稱腕姿改善其後被使用者否決，該結論撤回；舊判讀及兩筆人工回饋分別保留。自動QC保留所有旗標與非零退出碼。

**不足/未測**：V003與V004共2張實際審圖、3項逐圖問題，基本手別與旋轉檢查失效。13個唯一來源/合成PNG中4張觸發邊緣色污染啟發式，尚未逐項確認。新腕掌模型未實作，人物候選數0。

- 證據：[OWNER_REPAIR_WORKFLOW.md](OWNER_REPAIR_WORKFLOW.md)

- 證據：[reviews/OWNER-V004-WRIST-002.md](reviews/OWNER-V004-WRIST-002.md)

- 證據：[checks/technical-A01/report.json](checks/technical-A01/report.json)

- 證據：[../R006/reviews/ASTRA-review-process-audit.md](../R006/reviews/ASTRA-review-process-audit.md)

## S08 分步結論與後續決策

**輸入**：各步實際結果、耗時、失敗與使用者回饋

**操作**：標改善/不足/未測與證據強度，保存全部檔案與checksum

**輸出**：WORKFLOW.md、step-assessment.json、outcome、checkpoint

**實際狀態**：有評估記錄

**改善/成果**：每步輸入、操作、產物、改善與不足都有MD與統一HTML入口；追加人工更正及新attempt，不把失敗紀錄改成通過。另開R006做匹配A/B，不混入R005探索結果。

**不足/未測**：尚未得出八方向完整人物成功率；不宣稱技能已優化或A/B有普遍優勝者。後續討論須依新缺陷追加記錄。

- 證據：[WORKFLOW.md](WORKFLOW.md)

- 證據：[OWNER_REPAIR_WORKFLOW.md](OWNER_REPAIR_WORKFLOW.md)

- 證據：[../R006/contracts/ab-v1.json](../R006/contracts/ab-v1.json)

## 原始產圖與比較

| Case | 原始圖片 | 提示詞 | 比較 |
| --- | --- | --- | --- |
| R005-NW-F03-BODY-A01 | [raw PNG](attempts/R005-NW-F03-BODY-A01/raw.png) | [實際提示詞](attempts/R005-NW-F03-BODY-A01/prompt.txt) | [骨架量測](checks/pose/R005-NW-F03-BODY-A01/MEASUREMENT.md) |
| R005-NW-F03-BODY-A02 | [raw PNG](attempts/R005-NW-F03-BODY-A02/raw.png) | [實際提示詞](attempts/R005-NW-F03-BODY-A02/prompt.txt) | [骨架量測](checks/pose/R005-NW-F03-BODY-A02/MEASUREMENT.md) |
| R005-NW-F03-RIGHT-ARM-A01 | [raw PNG](attempts/R005-NW-F03-RIGHT-ARM-A01/raw.png) | [實際提示詞](attempts/R005-NW-F03-RIGHT-ARM-A01/prompt.txt) | [骨架量測](checks/pose/R005-NW-F03-RIGHT-ARM-A01/MEASUREMENT.md) |
| R005-NW-F03-RIGHT-ARM-A02 | [raw PNG](attempts/R005-NW-F03-RIGHT-ARM-A02/raw.png) | [實際提示詞](attempts/R005-NW-F03-RIGHT-ARM-A02/prompt.txt) | [骨架量測](checks/pose/R005-NW-F03-RIGHT-ARM-A02/MEASUREMENT.md) |
| R005-NW-F05-BODY-A01 | [raw PNG](attempts/R005-NW-F05-BODY-A01/raw.png) | [實際提示詞](attempts/R005-NW-F05-BODY-A01/prompt.txt) | [骨架量測](checks/pose/R005-NW-F05-BODY-A01/MEASUREMENT.md) |
| R005-NW-F05-BODY-A02 | [raw PNG](attempts/R005-NW-F05-BODY-A02/raw.png) | [實際提示詞](attempts/R005-NW-F05-BODY-A02/prompt.txt) | 觀測/比較中 |
| R005-NW-F05-RIGHT-ARM-A01 | [raw PNG](attempts/R005-NW-F05-RIGHT-ARM-A01/raw.png) | [實際提示詞](attempts/R005-NW-F05-RIGHT-ARM-A01/prompt.txt) | [骨架量測](checks/pose/R005-NW-F05-RIGHT-ARM-A01/MEASUREMENT.md) |

## 每步評估的界線

- 原始觀測中的衣服/鞋底代理點保留，不冒充實際骨關節或承重真值。
- 預期投影與實際像素觀測綁同一圖hash/尺寸；Astra曾見過3D姿勢概念，如實標expected_pose_seen=true。
- 對齊前原圖誤差和整層平移後結果分開；沒有逐關節fit或縮劍來掩蓋錯誤。
- 初輪與修正同時保留。修正採3D作edit target與裁切style atlas，是策略組合變更，不能單獨歸因某一字句。
- 視覺、骨架、alpha/QC、動作連續性與使用者接受是不同狀態。

## 產圖流程說明圖

下圖為產圖工具製作的流程示意，另存提示詞/原圖；它不是實測結果。

![流程示意圖](attempts/R005-DOC-WORKFLOW-A01/raw.png)

## 使用者補出的漏檢與局部修正

F05空手手別與腕姿由使用者補出，先前骨架/視覺審查未抓到。V004局部修正亦被使用者否決，因腕掌旋轉仍不自然。先前AI的LEFT支持與輪廓連續只留歷史判讀，不能當人體可達性證據。原右臂與區外像素不變為機械事實，不構成解剖合格。

[第一筆使用者回饋](reviews/OWNER-F05-FREE-HAND-001.md) · [V004再否決](reviews/OWNER-V004-WRIST-002.md) · [局部修正歷程](OWNER_REPAIR_WORKFLOW.md)

## 追溯入口

[凍結契約](contracts/formal-trial-v1.json) · [原始實際事件](workflow-events.jsonl) · [原始使用者要求](feedback.json) · [全輪入口](00_README.md)
