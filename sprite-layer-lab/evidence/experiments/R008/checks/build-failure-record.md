# 導引建置失敗記錄

2026-11-18，模型產圖呼叫前，建置程式兩次退出碼1。第一次無Python例外輸出；第二次加`-X faulthandler`確定Pillow的`ImageFilter.MaxFilter(1)`在原生函式發生integer divide by zero。兩次皆已寫出相同BODY/full導引，尚未完成手部多視角，不計為可用輸入。

修正為需要膨脹時才呼叫MaxFilter(3)，1像素濾鏡直接保留原圖。這是工具建置錯誤，不是產圖模型失敗或人物解剖驗收結果。原始AI影像呼叫數仍為0。
