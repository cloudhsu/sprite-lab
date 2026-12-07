# R017：警示定位與已知答案清理對照

文件ID：R017-ENTRY｜版本1｜2026-11-27｜狀態MEASURED／ART_REVIEW｜維護root｜接受使用者NOT_REVIEWED。

四張實圖原樣保留；本輪改善是檢查解讀，不是人物修復。實際診斷S-F02、NW-F05、NE-F03、W-F05，另外4個人工測例×A/B/C共12個處理輸出。產圖呼叫0，Luna只做能力恢復。

- [詳細逐步流程](WORKFLOW.md)
- [凍結契約](contracts/trial-v1.json)
- [實圖數據](checks/actual/report.json)／[已知答案數據](checks/synthetic-report.json)
- [已知答案圖板](previews/synthetic-A-B-C.png)
- [現有檢視器](http://127.0.0.1:8765/viewer/#version=R017-DIAG&direction=S&frame=1&inspection=R017-protection)

檢視器沿用R016的全部八方向64張原圖及745ms時間；僅四格新增診斷，其餘未重新作美術審閱。真實白暈數量UNKNOWN，NE雙銀邊、NW階梯等保留。B取鄰RGB候選未驗跨材質／連通體安全，維持EXPERIMENTAL。C刪alpha消旗已顯示誤傷，拒絕作自動預設。
