# 產圖數量與時間量測

文件ID：POSE-GEN-TIMING-001｜版本1.0｜2026-12-03｜狀態 實際紀錄／持續追加｜分類 內部研究｜維護 root｜來源 原Luna實際工具事件。

範圍是本次全動作製作的Pose R012起；不把先前layer、舊Pose、健康查詢或未派發準備計入本分母。每個模型圖集是一個可觀測內建image_gen呼叫，來源候選格、播放曝光和零生成校準另計。沒有把工具已回圖當作美術接受。

`tools/measure_generation_timing.py`以同一原Luna會話的實際wrapper call_id連接工具起訖時間，再核對原圖SHA。統計三個邊界：

1. **產圖工具耗時**＝匹配工具結果時間−該wrapper開始時間。含內建工具等待／執行開銷；不是未公開的純模型推論或API計費時間。
2. **派發到工具結果**＝工具結果−root具名claim。另含會話恢復、上下文與參照檢視。
3. **派發到收存**＝raw逐位元複製後的檔案時間−claim。檔案時間明列為收存代理，非provider時間；原圖與來源SHA仍獨立核對。

每項列樣本數、總和、平均、中位、最短與最長。首派發至最近收存的整段時距另外列，包含中途程式、覆核、診斷及排程空檔，不能和逐次耗時加總混用。尚未回圖的工作不填最終秒數。未公開的底層模型名稱、provider內部重試／request數、純推論時間及費用均UNKNOWN，不從角色token紀錄猜價格。

每次量測產生不可覆寫的M*.json快照；`viewer/generation-metrics.json`只投影最新快照及SHA。同一研究網頁顯示明細、統計範圍與刷新按鈕。`process_motion_job.py`每張完成無損匯出／QC後會自動追加量測；亦可獨立執行：

```powershell
python -X utf8 sprite-pose-lab/tools/measure_generation_timing.py --snapshot M-NEW-UNUSED-ID
```

M001/M002是首次補量測的10個已回圖呼叫；後續使用唯一時間戳快照追加，不回寫舊實驗或原始receipt。量測工具的標準unittest涵蓋ID精準匹配、三種時間邊界、進行中沒有終值、重複呼叫拒認及快照不可覆寫；不呼叫模型。

追加（量測1.1）：工具已回傳但尚未取得原圖，仍計呼叫與已結束的工具時間，另列TOOL_RETURNED_NO_RAW_COLLECTED，不當成完成回圖。宣告來源窗、已產生固定窗匯出收據的原生格及預定曝光分列；即使版型不符不能抽格，仍保留該次呼叫、raw與時間。六項標準測試另覆蓋此兩個分母邊界。

追加（量測1.2，原Astra覆核後）：只要有raw收據，便要求收據wrapper_call_id對應唯一開始與同ID返回事件，禁止回退別的唯一call；不符即拒絕刷新並保留前快照。仍在途與已返回無raw分開計數，平均旁顯示已返回samples。兩項新增標準反例：錯ID、缺匹配返回。舊17筆現場實際ID匹配未受此缺口影響；舊快照原樣保留。

追加（2026-12-04，計時v2）：tools/measure_generation_timing_v2.py沿同一原UUID事件計時。某JS wrapper字面含imagegen，但前置PowerShell失敗並exit，尚未呼叫影像工具。只按原Astra核對之特定CID及input/output完整hash分類為0image，另列preimage_wrapper_failures；其他未知wrapper不自動排除。原實際call仍保留同ID起訖、派工/收存延遲包含恢復成本。v1程式原bytes保留供P009的19筆固定快照來源；新process入口使用v2，同一viewer最新投影不分頁。
