# R012：Luna技能直接產圖，1個有效原圖與收存相容修正

2026-12-16｜本批結束｜原角色參照A01為作者尚未驗收。

使用者明示API額度已用完，沒有API時用Luna呼叫imagegen技能。本輪沿原角色、原B提示詞與兩種參照設計，不讀金鑰、不呼叫API。

原Luna第一項直接使用內建產圖，耗時38.596秒，得到1張原圖。為避免轉錄長提示詞，Luna以已驗通cmd讀凍結direct-call.js，再store／load原字串，由AsyncFunction直接執行。沒有worker Python產圖載入器，原圖的完整提示詞與唯一參照均符合核准封包。

Root首個收存器只接受「外層exec文字就是完整凍結script」的形式，因此匹配0，未派第二項。這是收存紀錄形式不相容，不是prompt漂移，也不是模型沒有回圖。原Astra獨立核對讀出的3076 bytes腳本／2604 bytes封包、唯一host產圖事件、同call終端、prompt、ref SHA、透明及artifact後，允許追加相容讀回。相容器另遇host command欄位為argv陣列的讀取問題，修正後保存同一張原圖，沒有再次產圖。

預定script、實際外層script、host-generation-event、gui-result、首次錯誤與Astra收據分別保留。raw SHA256為d7f2426f6a34a447514eb9af229815005f562654095ad1a334f11caac5d9c1c8。host generationId只作本機追蹤，底層影像模型仍UNKNOWN。

依本批原停止條件，後三項不派送；root已恢復原active hold位元。統計為1call／1raw／1個符合圖像條件樣本、0圖像重試，不冒稱完成四項比較。下一輪可事前綁定這張A01作既有控制樣本，再用已驗明兩種執行形式的收存器完成剩餘三張；跨批次重用與新呼叫分開計，作者驗收仍另列。
