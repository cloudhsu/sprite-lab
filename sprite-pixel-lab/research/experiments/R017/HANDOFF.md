# R017 整合交接

本輪 final 共9張：3張歷史重播＋6張後製候選；0產圖、0新raw、0修圖。新衍生美術全部作者尚未驗收。

原B raw與BOX已接受；重產1 BOX被否決而raw未驗收；B02 BOX僅相對偏好，沒有推定可接受或勝過原B，B02 raw未驗收。這些是父圖狀態，不轉授本輪輸出。

三基準重播全相同；局部標準unittest 8/8。機械9/9，共享checker 0/4 次呼叫有旗標，0次錯誤。共享逐檔模式檢查分母36。
本地處理與QC總耗時3.350675秒（不含舊模型產圖、後續文件收尾）；各輸出與階段耗時在statistics。

接入沿用viewer-integration.json。sources提供raw/control的path+sha256、transform；variants每列具source_id、control/candidate path+sha256、receipt_path與note。所有references為真實研究產物，不改viewer。

所有PNG與差異mask可由artifact index核對。1×/4×深淺底為完整128²/512²預覽；對照板顯示全人物，4×欄只省略了最底7px空白背景，沒有截掉前景。若要精確完整畫布比較，使用各final-*-4x.png，不把顯示板當sprite裁切。

固定ROI不是部件mask，造型可能位於範圍外；局部差異不是解剖或喜好判斷。沒有AI美術評分或新增作者驗收。

R017只以同float SRGB_FLOAT／LINEAR_FLOAT比較色彩編碼；Pillow歷史bridge另列精度差，不混作linear效果。原圖RGB按照sRGB編碼解讀是此實驗宣告的處理假設，不能據PNG未附profile就證明生成器的實際色彩管理。

|來源|bridge→sRGB float差異|sRGB→linear差異|同float配對alpha新增/移除|
|---|---:|---:|---|
|original-B|174|890|0/0|
|repeat-01|154|958|0/0|
|preferred-B02|153|929|0/0|

B02 bridge→sRGB float另新增1個可見alpha像素，同float色彩空間配對的alpha一致；不能歸因於linear-light。

