# ComfyUI 可追溯工作流方法

文件ID：COMFY-METHOD-001｜v0.3｜2026-12-17｜DRAFT；R003兩圖因臉部歪斜被退回，人物製作方法尚未驗證。

1. 固定題目、方向與動作相位、參照角色／姿勢／比例／掌向及接受範圍，引用既有Lab的真實檔案和hash。先正面靜態，再依各動作門檻擴方向；不把既有B或B02偏好當新圖接受。
2. 先凍結本輪假設、單一改動因素、baseline、判準、預算／停止條件。捕捉ComfyUI版本號＋Git commit／dirty、frontend、Python／Torch／依賴freeze、OS／CPU／GPU／driver、執行backend和實際啟動參數。
3. 保存UI workflow JSON、可執行API prompt JSON、當時 `/object_info` schema及各自SHA。節點畫面好看不代表API提交內容相同；每個參照明列用途／順序。節點參數包含實際seed、sampler／scheduler、steps、CFG、denoise、requested尺寸等。
4. 逐一列出實際模型、VAE、text encoder、LoRA、ControlNet／adapter的來源URL、revision、檔案SHA及授權；自訂節點記repository／commit／dirty／Python依賴。相同workflow檔名不足以重現；相同seed也不保證跨硬體／版本逐像素一致。
5. 原Astra覆核hash-bound工單後才開具名執行。保存API實際提交內容、prompt_id、排隊／執行／整體耗時、history／node輸出與錯誤、所有候選和中間產物；不靠自動重試刪掉失敗。模型呼叫、graph執行、raw候選、衍生格與成功分母分開。
6. 原圖逐位元保留真實尺寸／alpha。透明／crop／RGBA讀回、深淺底／matte／edge檢查與人物美術分開；沿用現有BOX／固定幾何基準作比較，不另造會改比例或左右手的清理預設。需要新節點只安裝當輪必要項並另記環境變動。
7. 每格保存完整手臂／手掌／武器與遮擋依據，查左右、腕肘肩、握持與刃柄軸。逐格／連播再查地面／pivot、世界位移責任、非等速時序及銜接。未知／正確遮住的部分不判PASS。
8. 各步寫目的、輸入hash、實際動作、改善／不足與下一輪理由；凍結後只追加amendment。沿同一viewer選實驗與階段，機械、AI、作者接受／發布各自獨立。只有實測新發現才續寫U日誌。
9. 依R003使用者回饋，未來覆核須明列臉部結構：依視角、頭部傾斜與表情檢視五官相對位置及輪廓扭曲，不能只因有完整頭部就通過。透視不等於五官必須左右對稱；不可用鏡射或變形消除失真來補算原圖合格。明顯缺陷先標出，不以這些未接受素材擴方向／動畫。此檢查項尚未經新實驗驗證。

R003已完成兩次SDXS CPU單步工作流、原生512²圖與精確請求／輸出紀錄；不是已驗證人物製作方法，也沒有作者美術接受。Windows venv啟動器不等於真正監聽服務的worker；後續資源監測須先核listener／子程序身分，分開每次RSS觀測、private／commit與OS生命週期峰值。R003原RAM收據追加更正，不回寫。Luna依技能的內建產圖與局部修圖可供對照，但本輪未呼叫，也不能當成ComfyUI結果。
