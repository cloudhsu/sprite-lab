# R020：輪廓不動，只試局部同源墨色

文件ID：R020-WORKFLOW｜版本1｜2026-11-27｜狀態TRIAL_COMPLETE_REJECTED｜維護root｜美術接受使用者PENDING。

```mermaid
flowchart LR
  s1["1｜固定兩端與37點"]
  s2["2｜同源硬RGB取色"]
  s3["3｜alpha與輪廓全保留"]
  s4["4｜起筆短黑線與殘亮階"]
  s5["5｜拒B保A"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
```

1. 已完成：保留R018/R019失敗；Astra唯讀提供同1254坐標的源／目標兩端，均為固定平移(-7,+6)。這些端點看過同一案例後觀測，非盲驗。
2. 已完成：凍結單候選契約。全圖alpha鎖定，RGB只在目標輪廓內側2px、指定ROI且排除head，來自同完整甲的8連通深墨。
3. 已完成：逐像素來源對應、新透明畫布重播、正常／放大三底對照；端點／mask不依回圖調整。
4. 已完成：root／Astra判原缺陷及新增突點、硬線、亮面損害；不自然就保A，不擴ROI。

生成0，這是局部材質合成，不宣稱完整來源天然吻合或解剖有新通過。

實際37點RGB變更、全圖alpha及區外0；兩端命中但上端像平頭短黑線，Astra已看1:1／三底／256畫布縮覽，保A。不延ROI。R021僅比較相同源點／目標點的兩端權重，另立契約，R020不回寫條件。

封存前另修正派生recipe繼承的舊final hash/scope/read-list，舊JSON存history，PNG未改；更正總收據位於evidence/publications/DEVLOG-20261127-R018-R021/recipe-metadata-correction.json。

執行的exit0與工具顯示摘要有紀錄，但原始stdout/stderr未另存byte檔，已在checks/execution-provenance.json如實標明；不重跑覆寫本輪，也不把摘要冒充raw log。下一輪執行前以子程序stdout/stderr獨立新檔保存。
