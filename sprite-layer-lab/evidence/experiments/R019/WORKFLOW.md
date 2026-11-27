# R019：完整肩甲在後，原身體作前景遮擋

文件ID：R019-WORKFLOW｜版本1｜2026-11-27｜狀態TRIAL_COMPLETE_REJECTED｜維護root｜接受使用者PENDING。

```mermaid
flowchart LR
  s1["1｜同完整肩甲來源"]
  s2["2｜X原圖不挖孔"]
  s3["3｜B另挖已知可見孔"]
  s4["4｜分離輪廓擴張與承托流失"]
  s5["5｜拒B保A"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
```

1. 已完成：保留R018固定半徑失敗，另凍結單格完整層／遮擋策略對照；不在舊試驗調參。
2. 已完成：固定原來源／metal mask／坐標，將完整甲放後面，A只在既有遠甲可見孔挖空作前景；保護髮頸、輸出新透明畫布配方與中間層。
3. 已完成：同座標三底色、原生及放大，量三個病灶點可見貢獻、保護區、孔洞與外區RGBA，Astra看實際圖後才決定。

預算0次生成、1個候選、0自動重試。失敗保留A，不修改孔或scale追求過關。

## 實際結論與演化

R019正式A/X/B三底及局部由既有Astra實看：X已接回上右弧墨，挖孔不是接墨必要條件；X/B右側都變厚、右下伸出袖外。B另有靠髮領內上端底色楔口與甲下沿/袖口亮底細縫。860新增可見，7全透明與1199降alpha只作量測支撐，不代表全部肉眼成洞。選A。

執行結果與分母見STATISTICS.md；原始contract不改，不調閾值追求過關。後續不同策略另立新輪次；本輪不新增生成或自動重試。日誌評估與相關R018/R019/R020合為同一研究案例，以免將同一病灶拆篇湊量。

封存前另修正派生recipe繼承的舊final hash/scope/read-list，舊JSON存history，PNG未改；更正總收據位於evidence/publications/DEVLOG-20261127-R018-R021/recipe-metadata-correction.json。

執行的exit0與工具顯示摘要有紀錄，但原始stdout/stderr未另存byte檔，已在checks/execution-provenance.json如實標明；不重跑覆寫本輪，也不把摘要冒充raw log。下一輪執行前以子程序stdout/stderr獨立新檔保存。
