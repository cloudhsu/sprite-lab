# R028儲存來源重播

另建忽略的runtime/REPLAY-R028-*，依原實驗相對路徑複製dispatch.py、analyze_sources.py、measure_weapons.py、contracts/trial-v1.json、observation-addendum-v1.json，兩張原生raw、astra-A/B-observations.json、01-A/B-target1024.png。量測wrapper以BASE.parent/R027讀取兩份凍結函式，因此隔離布局須同時在REPLAY根建立R027/measure_parts.py及check_assembly_eligibility.py，R028放同層子目錄；不得指回可寫的正式來源。

建立checks／previews後執行analyze_sources.py及measure_weapons.py，比對raw-pixel-report、geometry-report、兩份三底／兩份共座標窗／guide-and-source-cap-pair七個輸出hash，原檔不得寫入。重播使用相同原圖和同次AI點位，不能重現模型隨機性、獨立判手或新人物採用。同一Python／Pillow／numpy／Windows字型環境要求位元相等，不宣稱跨平台hermetic build。
