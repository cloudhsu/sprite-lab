# 2D 精靈圖研究｜ComfyUI 工作流實驗

文件ID：COMFY-ENTRY-001｜v0.5｜2026-12-18｜研究狀態：RESEARCH_ACTIVE｜R003兩張退回；R004兩張最終修臉合成均獲使用者接受。

本Lab研究透過ComfyUI節點圖製作可追溯的2D角色／像素素材：工作流本身、實際模型、參照控制、透明／尺寸、後製與逐格一致性。ComfyUI是執行器，影像模型另記；跨Lab方法優劣歸comparisons，原研究不搬動。

[方法](METHOD.md) · [計畫](EXPERIMENT_PLAN.md) · [統一研究網頁](viewer/index.html) · [U系列日誌](devlogs/index.html) · [實際下載收據](research/initialization/COMFY-INIT-20261217/download.json) · [硬體與FLUX評估](references/HARDWARE.md)

[ComfyUI能做什麼／這台筆電的適用工作](references/CAPABILITIES.md)：先做可重現的圖片後製，模型生成另選條件驗證。

目前下載官方 **v0.49.0**，commit `81ede5430d11d1b4020e8bf0d84fbf990896696e`。原始碼在 `runtime/ComfyUI`，Python依賴隔離於 `runtime/venv`。這些大檔／可重建環境不進Git；來源、版本、環境與啟動讀回保存research。軟體與模型的授權各自依原出處。

這台觀測到i7-1165G7、約32GB系統RAM與Intel Iris Xe。R003 CPU完成兩張512² RGB圖；服務端5.320／3.634秒，含保存讀回5.413／3.664秒。使用者已檢視兩張，均因臉部歪斜不採用，素材接受0/2；不以本組設定擴方向或動畫。GPU與FLUX仍未實測。真實worker各次RAM峰值UNKNOWN，8GiB執行期保護未驗證。[最新回饋與分母](research/reviews/OWNER-20261217-01/RESULTS.md) · [原執行結果（歷史）](research/experiments/R003/RESULTS.md) · [執行續記](research/experiments/R003/WORKFLOW-A01.md)。

ComfyUI本機介面預設 <http://127.0.0.1:8188>；研究入口使用 <http://127.0.0.1:8770/viewer/>，各輪沿同一頁。啟動命令在根目錄執行 `python sprite-comfyui-lab/tools/start_comfyui.py` 與 `python sprite-comfyui-lab/serve_viewer.py`；以實際健康檢查為準，不搶占既有服務。

每輪都要重新擷取實際版本／環境，保存UI圖與API JSON及模型／節點hash；模板見[run-manifest](templates/run-manifest.template.json)。升版建立新環境／紀錄，不回寫舊實驗。未公開的模型細節記UNKNOWN；作者尚未驗收明確另列。

從專案根執行環境快照範例：`sprite-comfyui-lab/runtime/venv/Scripts/python.exe sprite-comfyui-lab/tools/snapshot_environment.py --output sprite-comfyui-lab/research/experiments/R001/environment.json`。目的地必須是新檔；這只做版本與GET讀回，不執行graph。

快照的本機checkout／套件、啟動器歷史收據與實際server讀回分開。backend依`/system_stats`裝置回報，探針本身零產圖不代表服務從未產圖；全站歷史呼叫及未列出的模型為UNKNOWN，需各輪實際receipt補足。初始化原快照的scope更正見同目錄追加amendment。

R004已完成Luna整圖／頭頸裁圖修臉兩種輸入，各一回圖，工具等待37.639／17.293秒；一次較早路徑輸入失敗也列入累計3次影像工具請求。另一次唯讀reader寫收據失敗沒有呼叫產圖，記錄保留。Comfy只做8校正＋2固定遮罩合成，沒有再跑本機模型。兩合成遮罩外各0/259654變更；模型原生回圖、映射與最終圖分開看。[結果／限制](research/experiments/R004/RESULTS.md) · [逐步流程](research/experiments/R004/WORKFLOW-A03.md)。

U系列目前U001／U002兩篇草稿，各一TXT（FB／Muse三段Threads／IG）與六PNG同層，三平台均未發布，作者尚未驗收。U002記錄灰階遮罩解碼失敗、RGB校正與修臉對照，沒有用新版結果覆蓋原圖退回判斷。初始化零文章收據保留當時範圍。既有Pixel的B基準接受與B02 BOX相對偏好不傳給新ComfyUI結果。

2026-12-18[使用者驗收](research/reviews/OWNER-20261218-01/RESULTS.md)：R004最終修臉效果2/2接受。使用者認為A輪廓較深、觀感偏西方，B較柔和、觀感偏東方，兩者都可以，沒有選定勝組。此為本對圖的風格描述；原生回圖、完整人物其他部位、像素工藝與動畫沒有因此一併通過。原統計及AI收據保留當時尚未驗收的範圍，現況由追加回饋投影。U002文圖已同步圖片接受，文稿本身仍待作者驗收。
