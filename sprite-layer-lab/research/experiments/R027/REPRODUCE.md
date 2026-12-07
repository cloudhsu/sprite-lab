# R027 儲存來源重播

另建runtime/REPLAY-R027-*，複製analyze_sources.py、measure_parts.py、check_assembly_eligibility.py、contracts/trial-v1.json，三份原生raw與對應astra-*-observations.json，三張01-ROLE-target1024.png、checks/guide-render-report.json及contracts所需路徑。建立checks／previews後依序執行三程式；不改凍結實驗，不呼叫模型。

比對raw-pixel-report、source-geometry-report、assembly-eligibility三JSON及三底、共座標窗、來源對照板PNG之hash。只重播同一原圖與同一AI標點的處理，不能重現生成隨機性，也不是獨立重測手別。Python／Pillow／numpy／字型版本相同時要求位元相等。導引可另由prepare_guides.py讀凍結R004mesh／camera／renderer驗證；不得覆寫既有input。
