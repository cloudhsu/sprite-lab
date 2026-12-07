# R015 實驗統計

文件狀態：WORKING｜統計時間UTC 2026-11-20T06:55:17.420237+00:00

- 已完成實際呼叫：18；有回原圖：18；無圖：0；呼叫中：0。尚未呼叫的計畫不計入次數。
- 回圖呼叫耗時合計：4234.9秒；這是串行呼叫時間，不是實測費用。
- 新方向已有八格候選：7/7；中間合成版本不重複計成新產圖。
- 使用者正式接受：0；本輪使用者新找出的缺陷：0（尚未收到本輪逐格回饋）。root/Astra發現另列，不能冒充真人驗收。
- 底層影像模型未公開；gpt-6-luna是執行代理請求值。

| 嘗試 | 方向／來源 | 呼叫結果 |
| --- | --- | --- |
| [R015-E-BODY-A01](attempts/R015-E-BODY-A01/prompt.txt) | E/BODY | RAW_RETURNED |
| [R015-E-RIGHT-A01](attempts/R015-E-RIGHT-A01/prompt.txt) | E/RIGHT | RAW_RETURNED |
| [R015-N-BODY-A01](attempts/R015-N-BODY-A01/prompt.txt) | N/BODY | RAW_RETURNED |
| [R015-N-F05-BODY-REPAIR-A02](attempts/R015-N-F05-BODY-REPAIR-A02/prompt.txt) | N/BODY_REPAIR | RAW_RETURNED |
| [R015-N-RIGHT-A01](attempts/R015-N-RIGHT-A01/prompt.txt) | N/RIGHT | RAW_RETURNED |
| [R015-N-RIGHT-REPAIR-A02](attempts/R015-N-RIGHT-REPAIR-A02/prompt.txt) | N/RIGHT_REPAIR | RAW_RETURNED |
| [R015-NE-BODY-A01](attempts/R015-NE-BODY-A01/prompt.txt) | NE/BODY | RAW_RETURNED |
| [R015-NE-RIGHT-A01](attempts/R015-NE-RIGHT-A01/prompt.txt) | NE/RIGHT | RAW_RETURNED |
| [R015-S-BODY-A01](attempts/R015-S-BODY-A01/prompt.txt) | S/BODY | RAW_RETURNED |
| [R015-S-F03-SHOULDER-REPAIR-A02](attempts/R015-S-F03-SHOULDER-REPAIR-A02/prompt.txt) | S/BODY_SHOULDER_REPAIR | RAW_RETURNED |
| [R015-S-RIGHT-A01](attempts/R015-S-RIGHT-A01/prompt.txt) | S/RIGHT | RAW_RETURNED |
| [R015-SE-BODY-A01](attempts/R015-SE-BODY-A01/prompt.txt) | SE/BODY | RAW_RETURNED |
| [R015-SE-RIGHT-A01](attempts/R015-SE-RIGHT-A01/prompt.txt) | SE/RIGHT | RAW_RETURNED |
| [R015-SW-BODY-A01](attempts/R015-SW-BODY-A01/prompt.txt) | SW/BODY | RAW_RETURNED |
| [R015-SW-F07-RIGHT-REPAIR-A02](attempts/R015-SW-F07-RIGHT-REPAIR-A02/prompt.txt) | SW/RIGHT_RECOVERY_REPAIR | RAW_RETURNED |
| [R015-SW-RIGHT-A01](attempts/R015-SW-RIGHT-A01/prompt.txt) | SW/RIGHT | RAW_RETURNED |
| [R015-W-BODY-A01](attempts/R015-W-BODY-A01/prompt.txt) | W/BODY | RAW_RETURNED |
| [R015-W-RIGHT-A01](attempts/R015-W-RIGHT-A01/prompt.txt) | W/RIGHT | RAW_RETURNED |

## 成功／失敗的計算界線

有回原圖是工具呼叫成功，不代表美術合格。BODY放大、N/F05錯向、N/F03投影刃長、局部mask接縫分項保留在[來源判讀表](reviews/attempt-verdicts.json)與流程演進。機器旗標須列檢查單位與設定，真正視覺缺陷、規則誤報、看不清的UNKNOWN分開；技術QC完成後追加最終統計，不預填通過。

[逐步流程](WORKFLOW.md) · [實際呼叫與來源hash](checks/current-production-status.json)
