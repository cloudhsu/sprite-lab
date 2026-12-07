# R022：完整持劍部件的身體上下文對照

文件ID：R022-WORKFLOW｜版本1｜2026-11-27｜狀態PREFLIGHT_PENDING｜維護root｜覆核既有Astra｜接受使用者NOT_REVIEWED。

1. 已完成：讀目前方法0.18和R014/R015限制，選SE/F03，固定完整右臂／手／劍輸出與同視角幾何。
2. 已完成：準備同一1024目標、材質裁圖、右手握持參考；B只多同座標單色BODY參考，手形／畫風參考不變。凍結兩組各1call、共2、0重試，預先寫量測與停止條件。
3. NOT_STARTED：Astra看精確prompt／有序refs與肩肘腕／柄刃契約；新有界preflight通過才更新hold allowance。
4. NOT_STARTED：既有Luna順序執行A/B，只回原圖與實際呼叫資訊；兩份原圖取回前root不依A畫面改B。
5. NOT_STARTED：原圖量測、圖層完整／手別／alpha實看，必要時僅肩點整片平移作診斷；不把擬合點算驗證，UNKNOWN不當PASS。
6. NOT_STARTED：可用才進同一BODY正式合成；保留所有失敗／raw與檢查，形成新發現才寫日誌，完成後commit/push。

現有3D手塊未證明虎口／指節正確，回圖手別需獨立可見證據。這對是同一持久executor、各一次的探索性原始呼叫，非獨立盲驗或模型一般效益。
