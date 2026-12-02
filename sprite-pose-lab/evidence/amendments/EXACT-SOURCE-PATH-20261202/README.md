# 精確artifact完整路徑補核

文件ID：POSE-EXACT-SOURCE-20261202｜版本1.0｜日期2026-12-02｜狀態 PASS／追加來源精度核對｜維護root。

R010預審時原Astra指出collector在匹配tool output中只自動查basename。root另從相同call_id的實際output_hint JSON解析完整正規化C路徑、核source原檔SHA=raw SHA；不是只找檔名或最新mtime。R009兩份舊記錄也追加同樣PASS，原凍結metadata不回寫、沒有新產圖或修改raw。收據在R009-A.json／R009-B.json；後續R010/R011每job的source-precision.json沿同機制。
