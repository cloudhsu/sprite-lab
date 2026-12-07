# R021：同一批墨弧，只比較兩端權重

文件ID：R021-WORKFLOW｜版本1｜2026-11-27｜狀態TRIAL_COMPLETE_REJECTED｜維護root｜接受使用者PENDING。

```mermaid
flowchart LR
  s1["1｜同37點與來源"]
  s2["2｜只改兩端smoothstep"]
  s3["3｜35實改與2端保色"]
  s4["4｜起筆較柔但收筆提早"]
  s5["5｜拒C保A停止調參"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
```

1. 已完成：Astra複核R020後保A，單次R021只改37個許可點的RGB混合權重，不延ROI、不換源、不改alpha。
2. 已完成：凍結正規化t、smoothstep與0.25端段。B→C判兩端是否更自然，A→C判整體是否值得採用，未變37點外亮階仍需列限制。
3. 已完成：逐點輸出t/weight/RGB，原alpha及區外完全保留，透明畫布重播、三底與正常大小判讀。
4. 已完成：root／Astra獨立看起筆、收筆、硬弧與原亮階；若仍像貼線則保A，結束此格權重試驗，不繼續調參。

生成0，新候選1，沒有使用者美術接受。256畫布為診斷縮覽，不是已確認遊戲顯示尺寸。

實際37許可、35改色、2端點權重0；全alpha和區外保留。既有Astra實看正式1:1／三底／512縮覽後仍保A：起筆較柔、收筆提早、短弧與外亮階未解，沒有可辨整體改善。按契約結束此格權重試驗，不再微調。與R018～R020合為一個案例日誌，不拆多篇。

封存前另修正派生recipe繼承的舊final hash/scope/read-list，舊JSON存history，PNG未改；更正總收據位於evidence/publications/DEVLOG-20261127-R018-R021/recipe-metadata-correction.json。

執行的exit0與工具顯示摘要有紀錄，但原始stdout/stderr未另存byte檔，已在checks/execution-provenance.json如實標明；不重跑覆寫本輪，也不把摘要冒充raw log。下一輪執行前以子程序stdout/stderr獨立新檔保存。
