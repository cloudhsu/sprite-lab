# R022：完整持劍部件的身體上下文對照

文件ID：R022-WORKFLOW｜版本2｜2026-11-27｜狀態 A_EXECUTING／B_NOT_STARTED｜維護root｜覆核既有Astra｜接受使用者NOT_REVIEWED。

1. 已完成：讀目前方法0.18和R014/R015限制，選SE/F03，固定完整右臂／手／劍輸出與同視角幾何。
2. 已完成：準備同一1024目標、材質裁圖、右手握持參考；B只多同座標單色BODY參考，手形／畫風參考不變。凍結兩組各1call、共2、0重試，預先寫量測與停止條件。
3. 已完成：既有Astra實看精確prompt／有序refs，發現 `Rwrist` 是握柄軸代理；保留v1，追加v2，真正腕口與掌中心另量。Astra複審後有界放行，hold保持active，只新增兩個指定job。五項guard測試及全套28項標準unit測試通過，均未呼叫模型。
4. 進行中：A的CLI在thread/resume遭同會話writer衝突，exit1、事件空、無raw、產圖0次。保留紀錄，再經既有Astra確認，從同一GUI會話恢復；turn `01a21c84-2150-7f21-a580-adc14c608e7a`。B尚未啟動。兩份原圖取回前root不依A畫面改B，B仍須A的exact-call映射與raw hash支持。
5. NOT_STARTED：原圖量測、圖層完整／手別／alpha實看，必要時僅肩點整片平移作診斷；不把擬合點算驗證，UNKNOWN不當PASS。
6. NOT_STARTED：可用才進同一BODY正式合成；保留所有失敗／raw與檢查，形成新發現才寫日誌，完成後commit/push。

現有3D手塊未證明虎口／指節正確，回圖手別需獨立可見證據。這對是同一持久executor、各一次的探索性原始呼叫，非獨立盲驗或模型一般效益。

```mermaid
flowchart TD
  A[固定 SE/F03 完整右臂與劍] --> B[相同目標／材質／右握持參考]
  B --> C[Astra 預審：修正握柄代理與真腕口語義]
  C --> D[v2 契約與兩組 hash 綁定]
  D --> E[A：前三圖／B：再加同座標灰人體]
  E --> F[同一 Luna 各一次，保留 raw 與實際工具參數]
  F --> G[先量原圖／手別／完整性／透明度]
  G --> H{必要來源檢查是否支持}
  H -->|支持| I[整層肩根定位，其他點獨立檢查，再合成]
  H -->|未知或失敗| J[保留失敗，不計完整部件通過]
  I --> K[同底同座標覆核與去留]
  J --> K
```

## 已有改善與仍不足

- 預審避免把握柄中心當腕骨；沒有導引真值的腕口不套座標／長度門檻。握柄內插值是衍生點，不增加獨立證據分母。
- CLI外層程式結束不是產圖成功：須看內層exit、工具事件與exact-call原圖。派送衝突、模型呼叫、回圖與美術通過分開統計。
- 目前未完成兩張回圖，尚無「增加身體上下文改善比例」的結果。沒有新正式合成、新動畫或使用者接受。
- 後續完整部件、定位、合成與日誌每步仍須追加實際輸出與失敗原因；本版只呈現到已執行階段。

來源：`contracts/trial-v2.json`、`contracts/amendment-001.json`、`checks/measurement-policy.json`、`reviews/astra-preflight-v2.json`、`contracts/transport-amendment-001.json`、`checks/transport-failure-A.json`、`attempts/*`。初稿保留於 `history/WORKFLOW-v1-before-recovery.md`。
