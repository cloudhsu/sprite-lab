# R008：提示詞執行偏差，停止這批

2026-12-15｜狀態 OFF_PROTOCOL／原圖保留｜不是有效B重產樣本。

1. 固定原R004 B prompt、原身份圖位元，原Luna預算兩次內建產圖、零重試；Astra核對candidate-v2後允許派送。
2. Luna第一次consume因受限token無法寫claim，當時0 image calls、claim不存在。Root以正常權限執行相同guard成功；沒有改prompt或預算。見checks/dispatch-recovery.json。
3. Luna執行一次imagegen，耗時36.591秒，回圖已產生。
4. Root精確匹配預定wrapper，發現實際exec把Style/medium從B像素風換成A普通2D插畫。匹配數0觸發停止，未收成成功gui-result，也不派第2張。
5. 以唯一實際wrapper與同cell terminal讀回結果，將actual-function-call.js.snapshot、actual-tool-packet.json、原圖raw.png及deviation-result.json一起保存。原圖與工具artifact逐位元相同；未縮圖、未修繪。
6. 恢復原active hold位元。checks/close.json記錄恢復；statistics.json計1call、1raw、0有效B、1執行失敗、0美術驗收，剩餘1次不用。

改善：原圖真的生成不再被當作實驗條件成立，收存匹配阻止這張混入B重產統計。不足：事後核對才發現人工轉錄偏離，已花一次產圖。這不是模型生成品質的可解讀A/B結果，也不代表作者拒絕該圖。

下一輪R009改為工具直接讀hash核准的JSON封包；同一次bytes做hash與解碼，短JS驗job／預期hash／結構後才imagegen，領取紀錄排他寫入。R008不回寫，不把新輪次冒稱原流程成功。
