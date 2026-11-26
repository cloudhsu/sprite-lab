# 初次全向瀏覽器檢查

CDP在原本已開的SE頁僅導航hash，新版R015-V001當時不在該頁記憶中的舊catalog，Deep link斷言失敗。原報告與程式保留。檢查器恢復R014已有的Page.reload(ignoreCache=true)初始條件；檢視器也補上「hash指向記憶中未知版本時重新讀catalog」分支，避免使用者在長開頁面點新版本連結時仍停舊版。不是產圖失敗。
