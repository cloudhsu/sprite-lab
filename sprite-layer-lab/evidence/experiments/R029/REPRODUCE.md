# R029儲存來源重播

另建忽略runtime/REPLAY-R029-*，保留APP/evidence/experiments/R029形狀；複製dispatch.py、measurement_core.py、analyze_sources.py、measure_weapons.py、presentation.py、contracts/trial-v1.json與observation-addendum-v1.json、兩raw／astra-A/B-observations、01-A/B-target1024.png。在同層R027放凍結check_assembly_eligibility.py，供wrapper驗軸與位置；不指回可寫正式來源。

建立checks／previews與隔離viewer/catalog.json空fixture，執行三程式，核raw-pixel-report、geometry-report、guide-and-source-viewports、A/B三底、共同裁窗與兩張實際點圖共9輸出hash。fixture catalog只讓標點渲染程式隔離執行，不當真實網頁結果；正式viewer另驗。原始實驗不寫入、0新imagecall，來源生成隨機性與AI判讀未重現或獨立重測。

同本機Python／Pillow／numpy／Windows字型要求位元相等。固定inverse由contract取得，不從bbox推倍率；所有點和半徑只換算一次。原生圖與canonical顯示分開，後者不是新的生成或正式人物。
