# R018：固定來源，只比較肩甲可見遮罩

文件ID：R018-WORKFLOW｜版本1｜2026-11-27｜狀態TRIAL_COMPLETE_REJECTED｜維護root｜接受使用者PENDING。

```mermaid
flowchart LR
  s1["1｜固定3格與原來源"]
  s2["2｜1px原墨遮罩候選"]
  s3["3｜區外0但病灶未命中"]
  s4["4｜三底看孤點與短尾"]
  s5["5｜拒B保A"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
```

1. 已完成：根據同一Astra查核，先將NW薄墨問題定位到完整來源／可見mask／成圖差異，建立零生成對照。
2. 已完成：凍結contracts/trial-v1及三格來源hash。原有所有層、坐標、scale和時間固定，B只加回原來源的有界深墨；不調半徑或閾值。
3. 已完成：執行F05主例、F04相鄰、F06異手臂相位對照，保留完整來源、舊／新mask、新層與透明畫布重播。
4. 已完成：深淺／青綠底、原生與同座標放大，root／Astra判讀改善及誤傷；失敗則不擴。
5. 已接回原網頁並保存去留與演化；與相關R019～R021合併評估同一案例日誌，整合檢查與commit/push待本階段完成。

呼叫預算0；Luna不需執行新生成，generation-hold維持原樣。恢復原墨線仍不是美術自動通過。

## 實際結論與演化

R018實際三格三底圖已由既有Astra看過，均拒B並保A：F04上弧仍未接起，F05新增孤點與右尾，F06上方斷弧與游點。固定1像素／色值條件依約不擴，F05主ROI未命中。head/outscope0只證明局部，不證明修到病灶。

執行結果與分母見STATISTICS.md；原始contract不改，不調閾值追求過關。後續不同策略另立新輪次；本輪不新增生成或自動重試。日誌評估與相關R018/R019/R020合為同一研究案例，以免將同一病灶拆篇湊量。

封存前另修正派生recipe繼承的舊final hash/scope/read-list，舊JSON存history，PNG未改；更正總收據位於evidence/publications/DEVLOG-20261127-R018-R021/recipe-metadata-correction.json。

執行的exit0與工具顯示摘要有紀錄，但原始stdout/stderr未另存byte檔，已在checks/execution-provenance.json如實標明；不重跑覆寫本輪，也不把摘要冒充raw log。下一輪執行前以子程序stdout/stderr獨立新檔保存。
