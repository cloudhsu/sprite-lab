# 2D 精靈圖研究｜ComfyUI 工作流實驗

文件ID：COMFY-ENTRY-001｜v0.1｜2026-12-17｜研究狀態：INITIALIZED_NOT_RUN｜維護root｜美術接受：使用者。

本Lab研究透過ComfyUI節點圖製作可追溯的2D角色／像素素材：工作流本身、實際模型、參照控制、透明／尺寸、後製與逐格一致性。ComfyUI是執行器，影像模型另記；跨Lab方法優劣歸comparisons，原研究不搬動。

[方法](METHOD.md) · [計畫](EXPERIMENT_PLAN.md) · [統一研究網頁](viewer/index.html) · [U系列日誌](devlogs/index.html) · [實際下載收據](research/initialization/COMFY-INIT-20261217/download.json) · [硬體與FLUX評估](references/HARDWARE.md)

[ComfyUI能做什麼／這台筆電的適用工作](references/CAPABILITIES.md)：先做可重現的圖片後製，模型生成另選條件驗證。

目前下載官方 **v0.49.0**，commit `81ede5430d11d1b4020e8bf0d84fbf990896696e`。原始碼在 `runtime/ComfyUI`，Python依賴隔離於 `runtime/venv`。這些大檔／可重建環境不進Git；來源、版本、環境與啟動讀回保存research。軟體與模型的授權各自依原出處。

這台觀測到i7-1165G7、約32GB系統RAM與Intel Iris Xe。初始採CPU，GPU加速與模型可執行性尚未驗證；目前沒有下載模型或執行人物產圖，不能把環境可啟動當成FLUX可用或方法通過。

ComfyUI本機介面預設 <http://127.0.0.1:8188>；研究入口使用 <http://127.0.0.1:8770/viewer/>，各輪沿同一頁。啟動命令在根目錄執行 `python sprite-comfyui-lab/tools/start_comfyui.py` 與 `python sprite-comfyui-lab/serve_viewer.py`；以實際健康檢查為準，不搶占既有服務。

每輪都要重新擷取實際版本／環境，保存UI圖與API JSON及模型／節點hash；模板見[run-manifest](templates/run-manifest.template.json)。升版建立新環境／紀錄，不回寫舊實驗。未公開的模型細節記UNKNOWN；作者尚未驗收明確另列。

從專案根執行環境快照範例：`sprite-comfyui-lab/runtime/venv/Scripts/python.exe sprite-comfyui-lab/tools/snapshot_environment.py --output sprite-comfyui-lab/research/experiments/R001/environment.json`。目的地必須是新檔；這只做版本與GET讀回，不執行graph。

快照的本機checkout／套件、啟動器歷史收據與實際server讀回分開。backend依`/system_stats`裝置回報，探針本身零產圖不代表服務從未產圖；全站歷史呼叫及未列出的模型為UNKNOWN，需各輪實際receipt補足。初始化原快照的scope更正見同目錄追加amendment。

U系列目前零文章。形成實測發現後，U001起每篇一TXT（FB／Muse三段Threads／IG）與六PNG同層，維護同一日誌頁。既有Pixel的B基準接受與B02 BOX相對偏好不傳給新ComfyUI結果。
