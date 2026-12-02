# 本輪診斷核對

文件 ID：POSE-W-VERIFY-20261202｜版本 1.0｜日期 2026-12-02｜狀態 來源／軟體核對完成；缺陷未修復｜維護 root｜分類 內部研究。

- [原作者回饋](feedback.json)、[新增跨格回饋](grid-feedback.json)分別保留原話、來源 SHA 與格數；舊 AI 覆核不回寫。
- 原 W raw 與 GUI 的具名 job、raw/source SHA 相同；V001／V002 W 共用原圖。F08 原生與播放選格綁定分列，沒有新增使用者接受。
- [44 個來源](model-visibility.json)全部重讀 hash／size 一致；六相位用原 renderer 重播 depth、part IDs、front mask 相符。F02 刀刃露出與手臂被遮分開，比例不冒充骨長或成圖真值。
- 指定跨格刀尖 ROI 重讀 170 個 alpha≥128 像素；x417／418 的指定 y 範圍各有 11／10 個，原缺陷仍在。此數不是全圖自動分割總量。
- R006 C001 的 1092 個凍結檔案核對通過；原實驗、原圖、日誌 TXT／PNG 均未改動。shared hold 仍 active、SHA99aae1619e001495ff7d6d204f25042dda88fa82d7124b4a6d4f84f093211ef0。
- [Browser A02](browser-QA-A02.json)：兩版共 14 個 W 原生格畫面、F08 重用、S 不受 W 回饋影響、1280／390 寬度均核對通過。作者回饋、舊 AI 判讀、3D 核對、品質未知分開顯示。A01 的測試字面預期錯誤與原腳本保留在 history，不冒充產品修復。
- 同一流程閱讀頁已由現行 MD 刷新，23 個來源，source_writes=0；Git whitespace 檢查通過。

新產圖 0。原 Astra 的本次覆核尚未取得；沒有替代角色、沒有放開 hold、沒有升級預設生成配方。這次只提交可獨立完成的作者回饋及診斷，後續 A/B 仍是待預審提案，不宣稱完成完整研究階段或通過美術驗收。
