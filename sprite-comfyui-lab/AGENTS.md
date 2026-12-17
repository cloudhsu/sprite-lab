# ComfyUI Lab 工作規則

沿用根AGENTS、LAB_GOVERNANCE與registry。`runtime/ComfyUI` 是忽略版控的第三方程式，不將上游程式或模型混入專案程式碼授權。

- 每輪呼叫前保存實際ComfyUI版本號、Git commit／dirty狀態、Python／Torch／依賴lock、frontend版本及node schema hash；不能只寫latest。
- UI workflow JSON與實際提交API prompt分別保存並記hash，包含模型、VAE、text encoder、LoRA、ControlNet等所有實際使用檔案的來源／版本／SHA-256及授權出處。自訂節點記repo、commit、dirty與依賴改動。
- ComfyUI是工作流執行器，不是影像模型名稱。Comfy本機、Luna內建工具、付費partner/API是不同執行路徑，不互相冒稱。
- 原generation-hold與目的地保護有效。軟體安裝／GET健康檢查是零產圖；產圖須另凍結實際workflow、模型／輸入／完整手腳與遮擋契約、具名預算／停止條件，經既有Astra覆核後才執行。沿用原Luna／Astra角色，不自行替換。
- 原始研究、所有失敗／候選／中間圖／工作流／檢查在research，根evidence只管後續技能蒸餾；不建立本Lab/evidence。
- 原圖保留真實尺寸與alpha，不拿後製128²冒充模型原生128²，不用換手、縮劍或逐格縮放／置中過關。固定畫布／地面／pivot／動作時間沿各輪契約，機械／AI／作者接受分開。
- 預設啟動只監聽127.0.0.1、CPU、offline、停用custom與partner nodes。需要其他backend／節點時按實際工作流建立具名版本與環境記錄，不改舊環境收據假裝相同方法。
- 環境、原始模型檔、快取、資料庫與暫存output留runtime且不提交；實驗用輸入／輸出另逐位元保存到本輪research，記原路徑／prompt_id／node_id／seed／實際耗時。初始化不當作產圖成果或發布文章。
