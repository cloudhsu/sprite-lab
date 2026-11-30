# R001：從相同骨架到兩張完整人物

文件 ID：POSE-R001-WF｜版本 1.0｜2026-11-30｜狀態 COMPLETED_DIAGNOSTIC_NOT_ADOPTED｜分類：內部研究｜維護 root。

| 步驟 | 實際工作 | 改善／不足與下一步 |
| --- | --- | --- |
| 1 讀回 | 讀 pose 草案、共用 ART_BRIEF、原相機／mesh／關節與 layer 暫緩紀錄 | 沿用暫定畫風與相同相位，不拿歷史成圖當同期 layer 對照 |
| 2 角色恢復 | 原 Luna thread 可讀、idle，健康檢查確認新 cwd 可讀與 image_gen 可呼叫 | 回覆沿用舊 R039 標頭，當作本次健康回覆保存，不改寫成新生成；模型底層仍 UNKNOWN |
| 3 輸入準備 | 複製 11 份來源；同一組 20 關節與相機重投影誤差小於 1e-6px | 預期 1254 的色塊原圖實為 512，第一次準備停止；失敗與程式快照保留 history/PREPARE-A01。只對導引宣告固定等比放大後再建，不修人物 |
| 4 凍結設計 | 同一身份圖、同一文字與標註；A 骨架，B 額外同姿勢體積；兩張完整人物 | 骨架是 X-ray，不能強求隱藏手可見。右手 proxy 沒有手指真值；可見手別需另看，遮住是 UNKNOWN |
| 5 原 Astra 預審 | 實看三圖；指出握點／腕口語義與標字重疊，保留舊版後同步修兩組；精確核30hash，加入review後31檔 | 8項標準unittest過；原hold保持active，只開2個pose-only工作，各1次、0重試 |
| 6 原 Luna 生成 | A確認原圖及無拒絕後才派B，兩張均1254RGBA、alpha0..255；exact artifact複製hash同源 | 原始提示詞／有序refs／metadata均留；同一會話的無跨讀只屬流程約束，不宣稱技術盲測 |
| 7 檢查與覆核 | 兩張edge-fringe旗標，明暗底後加飽和青底逐張覆核；Astra另觀察代理點 | A刀尖34.649±2px、B14.001±2px；握點／踝骨與20px柄軸不可觀測，UNKNOWN。兩張空手相位皆偏離，未採用 |
| 8 關閉與保留 | 兩張原圖／exact複製候選輸出都保存；兩個allowance關閉，原hold逐byte恢復 | 沒修圖、沒再生成湊通過；layer仍暫緩；原圖、mask沒有新造或假冒，這輪是完整人物 |
| 9 檢視與日誌 | 同一pose viewer能切A/B、三底及骨架對照；P001一TXT與六PNG同層，來源另存evidence | A01建議修第四卡截字；保留舊卡後改同座標中文示意，A02核可草稿；未發布，人物尚未驗收 |

本輪用內部實驗記錄追每步；日誌是另一份給讀者的草稿。模型未暴露的欄位保留 UNKNOWN。作者尚未驗收。

原逐步事件見 events.jsonl；執行前文件保留於 history/BEFORE-CLOSEOUT。程式量測、AI判讀與作者接受的分母見 STATISTICS.md，完整結果見 outcome.json。下一輪只提案空手臂局部上下文，尚未啟動或擴動畫。

```mermaid
flowchart TD
A["11來源／20投影關節"] --> B["骨架與同骨架加體積"]
B --> C["原Astra修握點語義／核精確hash"]
C --> D["原Luna串行各1次"]
D --> E["2原圖／2殘邊旗標"]
E --> F["逐張三底／同名代理觀測"]
F --> G["兩張空手相位偏差／未採用"]
G --> H["關額度／原hold逐byte還原"]
H --> I["同一viewer／P001六圖草稿"]
```
