# R018 整合交接

本輪 final 共6張：3張歷史重播＋3張後製候選；0產圖、0新raw、0修圖。新衍生美術全部作者尚未驗收。

原B raw與BOX已接受；重產1 BOX被否決而raw未驗收；B02 BOX僅相對偏好，沒有推定可接受或勝過原B，B02 raw未驗收。這些是父圖狀態，不轉授本輪輸出。

三基準重播全相同；局部標準unittest 8/8。機械6/6，共享checker 1/4 次呼叫有旗標，0次錯誤。共享逐檔模式檢查分母24。
本地處理與QC總耗時2.888812秒（不含舊模型產圖、後續文件收尾）；各輸出與階段耗時在statistics。

接入沿用viewer-integration.json。sources提供raw/control的path+sha256、transform；variants每列具source_id、control/candidate path+sha256、receipt_path與note。所有references為真實研究產物，不改viewer。

所有PNG與差異mask可由artifact index核對。1×/4×深淺底為完整128²/512²預覽；對照板顯示全人物，4×欄只省略了最底7px空白背景，沒有截掉前景。若要精確完整畫布比較，使用各final-*-4x.png，不把顯示板當sprite裁切。

固定ROI不是部件mask，造型可能位於範圍外；局部差異不是解剖或喜好判斷。沒有AI美術評分或新增作者驗收。

自適應32色只是每圖可見縮格RGB的MEDIANCUT、無抖色，沒有語意部位保護。三個來源的自適應配置色盤各32色，兩兩精確RGB交集為0；固定P1配置交集32。這是集合漂移，沒有單獨證明感知不一致或美術失敗。

唯一共享旗標為repeat-01／ADAPTIVE32的matte-residue：296px（整畫布1.81%）近灰白、bbox(46,17,80,106)。checker原文推測可能是編輯器棋盤殘留；本輪沒有把該啟發式推測改記為已證實缺陷，也沒有刪色修補；需人工核對其是否其實對應角色灰白材質。

