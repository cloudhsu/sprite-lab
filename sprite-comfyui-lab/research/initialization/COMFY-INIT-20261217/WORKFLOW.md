# ComfyUI Lab 初始化與下載紀錄

2026-12-17｜root｜使用者要求建立ComfyUI實驗室、下載開源程式，並在研究中記錄實際ComfyUI版本。

1. 讀AGENTS、LAB_GOVERNANCE、registry與既有Lab／日誌工具，確認研究留各Lab/research、runtime忽略、根evidence只供技能蒸餾。先保存舊root文件與Git版本，原始研究不搬動。
2. 查官方release API與手動安裝文件，取得v0.49.0穩定版；下載前先忽略本Lab/runtime，再clone該tag，不取可漂移master。`download.json`保存URL、tag、commit `81ede5430d11d1b4020e8bf0d84fbf990896696e`、版本原文、requirements與LICENSE hash、實際命令／stdout／stderr及大小。
3. 查到Intel i7-1165G7、約32GB RAM、Iris Xe，driver31.0.101.5388。初始nvidia-smi不在PATH；CIM低權限讀取失敗，改以明確PowerShell檔案讀回。AdapterRAM欄位不當可用VRAM。
4. 建隔離Python venv。第一次ensurepip回傳1，原因未確認；在同一新環境執行ensurepip成功，沒有改系統Python。安裝官方CPU Torch和上游requirements，兩步各自完整log／exit code／SHA及時間保存dependencies-01，最後保存pip freeze。
5. 環境實際Python3.14.6、Torch2.16.0+cpu、ComfyUI0.49.0、frontend1.61.21；完整依賴以lock為準，不推成模型本身版本。沒有下載任何checkpoint或FLUX權重。
6. 建Lab規範、方法、首輪規劃、U系列空日誌、workflow與run-manifest模板。模型／VAE／encoder／LoRA／ControlNet／custom node都要各記來源／版本／hash，ComfyUI和Luna不是同一生成路徑。
7. 以固定source commit啟動ComfyUI：只監聽127.0.0.1:8188、CPU、offline、停用custom nodes。GET system_stats、object_info、queue、history、models/checkpoints均回應；719種node schema存快照，queue/history/checkpoints為空。未POST任何graph，模型呼叫0。
8. 保存environment.json、實際API原始JSON與hash、pip lock、硬體與啟動參數。正式snapshot排除server PID；PID／程序狀態與持續log只在忽略的runtime。每輪另用新目的地擷取環境，不覆寫凍結收據。
9. 建同一研究頁8770與獨立U日誌頁，讀正式環境快照。研究服務沿用共用HTTP邊界並封鎖runtime，不把程式庫／權重當可下載的研究成果。日誌維持0篇，不以軟體下載充當人物實驗成果。
10. 接入registry與治理／root入口。全Lab結構檢查揭露原有Pixel references／evolution缺項，以及Layer兩篇Muse附件的投影過期；只補當前結構事件與刷新派生投影，不捏造歷史事件，不改原作者TXT／PNG／MD或舊實驗。
11. 新增標準unittest驗runtime不可服務、編碼路徑／父目錄穿越阻擋、正式receipt可讀與單Lab結構；另保留初次全域檢查及後續驗證收據。ComfyUI與Lab網頁的實際HTTP／瀏覽器讀回另存checks。

FLUX評估依官方模型卡和本機觀測：較小klein4B仍列約13GB VRAM配置，本機內顯／系統RAM不等同此GPU配置。CPU或量化能否載入／完成與單張速度未實測，不保證可跑；先做節點／後製，人物生成可沿用既有Luna。這是硬體適用性判斷，不是模型benchmark。

已完成的是程式下載、隔離環境、版本與API快照、研究結構。尚未執行R001以上graph／模型實驗、未有美術接受、未發布U文章。下一步先凍結無模型的RGBA讀入／輸出小測，模型產圖另選適合backend並具名預審。

12. 瀏覽器首次檢查錯用`#app`，保留失敗與DOM診斷，確認實際為`#vue-app`及graph canvas後修正測試。新讀回通過；初次資源缺少提示不當作模型已齊備，沒有按下載或提交graph。
13. Astra發現快照器把初始化CPU與零操作寫死，對後續換backend不可靠。保留原environment與原覆核，追加scope amendment；v2依實際server devices／argv讀回，分開本機checkout／launcher紀錄，服務歷史呼叫及未觀測模型記UNKNOWN。此次GET探針本身零提交另記，不能當全站統計。新增三個標準unittest檢查未知服務、非CPU裝置與明確停用旗標；共八項通過，全Lab結構檢查通過。
14. Astra再按上游旗標契約指出custom白名單可以豁免全部停用。快照器遇到白名單時改記UNKNOWN，並辨識partner另外兩個明確停用旗標；增加白名單兩種寫法的測試。初始化沒有白名單，既有v2原始讀回仍保留；後續是否實際載入節點須依各輪證據判定。
