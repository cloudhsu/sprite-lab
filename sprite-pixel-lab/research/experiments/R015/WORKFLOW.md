# R015 工作流程

1. 讀治理、METHOD、STYLE_TARGET及三份作者判定。凍結來源／歷史final／receipt／P1／convert／previews／checker／本工具與標準unittest hash。目的：限定相對偏好和接受範圍；不足：尚無候選結果。
2. 凍結0呼叫契約與每來源alpha128 bbox／uniform fit／origin；all-three歷史convert和本工具BOX逐像素重播，任一不符即STOP。改善：避免在不同底線上比較；不足：重播不等於新圖驗收。
3. 依契約只改alpha_threshold，其餘幾何、後製與無抖色規則固定。保存裁切、縮格/alpha、prequant中間（若適用）、final及實際色盤。改善：控制因素可重現；不足：不處理生成造型或語意部位。
4. 與各自BOX重播比較RGBA、共同可見RGB、透明新增／移除、粗ROI。R017另比同浮點sRGB／linear並保留精度bridge；R018記每來源色盤及集合漂移。改善：分開輪廓與顏色差異；不足：不構成美術分數。
5. 重用reference_pixels.previews產1×／4×深淺底；6張對照板只用真實候選整數放大，無合成重畫。機械檢查及四個共享checker模式保留原始stdout/stderr/exit code。改善：留下可核對結果；不足：旗標不代替作者或Astra判定。
6. 單調時鐘量本地處理與checker耗時，0image calls另列。最後重核輸入、契約、輸出hash/尺寸；列artifact index及讀回。作者尚未驗收，待root接入既有viewer／整合驗證；本工具不改viewer、日誌、hold、Git或舊研究。
