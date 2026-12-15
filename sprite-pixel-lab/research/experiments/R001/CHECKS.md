# R001 檢查與結案

2026-12-15｜root整合｜已完成研究／未發布草稿，不是作者美術接受。

- `contract.json` 在轉換前準備；來源與runner hash相符，0 API預算。Pyxel3.0.7安裝實際wheel SHA為 `a918a2dbb5b7c1ce1dce27f54e331931355858b3d9cca87eab4f5fdc133793e0`，符合當日PyPI官方資訊。
- `checks/mechanical-A02.json`：16實際PNG、palette、alpha、F08重用及來源hash通過；原生5ms模擬下相位起點為0/90/180/320/385/450/545/655ms。
- `checks/browser.json`：真實Chromium讀回16衍生PNG hash、深淺底16次逐格選擇、原生畫面320×190、once停F08與明示診斷循環。390px寬時canvas2×、native1×，無水平溢出。
- `checks/devlog-browser.json` 保留A01；`checks/devlog-browser-A02.json`核目前六卡SHA、搜尋、3段Threads複製與draft狀態。未發布任何社群內容。
- 標準unittest：`test_pixel_pipeline.py`5項通過，覆蓋可見黑色不能變透明、alpha127/128界線、二值輸出及非等速／once相位；`test_devlog_series.py`13項通過。不是自製測試runner。
- `devlog_series.py --lab pixel --check`通過：1篇6PNG、0發布、1草稿；既有layer/pose檢查亦通過且0投影變動。
- Astra既有角色：設計→指出背景／once／硬門檻→A02補驗→實圖與稿件覆核。收窄色盤因果後，X001 DRAFT-A02准作未發布草稿提交，作者尚未驗收。

不足：兩種濾鏡共用色盤，不能分離色盤的獨立效果；薄刃、衣物層次與細掌指尚不能據此通過。來源足位限制保留，互動視窗、裝置、碰撞與其他方向未跑。下一輪只改角色色盤，不增加模型呼叫。

操作備註：首次嘗試以PowerShell內嵌Python追加結構說明時因反引號字串解析失敗，未寫入文件；改用明確apply_patch修正。此為文件操作失敗，非AI產圖或轉換失敗。原A01異底渲染與兩圈仍完整保留，沒有重新生成素材。
