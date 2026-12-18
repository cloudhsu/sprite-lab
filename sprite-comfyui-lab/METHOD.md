# ComfyUI 可追溯工作流方法

文件ID：COMFY-METHOD-001｜v0.5｜2026-12-18｜DRAFT；R004固定遮罩合成已驗證，兩張最終修臉效果獲使用者接受；完整人物製作方法仍未驗證。

1. 固定題目、方向與動作相位、參照角色／姿勢／比例／掌向及接受範圍，引用既有Lab的真實檔案和hash。先正面靜態，再依各動作門檻擴方向；不把既有B或B02偏好當新圖接受。
2. 先凍結本輪假設、單一改動因素、baseline、判準、預算／停止條件。捕捉ComfyUI版本號＋Git commit／dirty、frontend、Python／Torch／依賴freeze、OS／CPU／GPU／driver、執行backend和實際啟動參數。
3. 保存UI workflow JSON、可執行API prompt JSON、當時 `/object_info` schema及各自SHA。節點畫面好看不代表API提交內容相同；每個參照明列用途／順序。節點參數包含實際seed、sampler／scheduler、steps、CFG、denoise、requested尺寸等。
4. 逐一列出實際模型、VAE、text encoder、LoRA、ControlNet／adapter的來源URL、revision、檔案SHA及授權；自訂節點記repository／commit／dirty／Python依賴。相同workflow檔名不足以重現；相同seed也不保證跨硬體／版本逐像素一致。
5. 原Astra覆核hash-bound工單後才開具名執行。保存API實際提交內容、prompt_id、排隊／執行／整體耗時、history／node輸出與錯誤、所有候選和中間產物；不靠自動重試刪掉失敗。模型呼叫、graph執行、raw候選、衍生格與成功分母分開。
6. 原圖逐位元保留真實尺寸／alpha。透明／crop／RGBA讀回、深淺底／matte／edge檢查與人物美術分開；沿用現有BOX／固定幾何基準作比較，不另造會改比例或左右手的清理預設。需要新節點只安裝當輪必要項並另記環境變動。
7. 每格保存完整手臂／手掌／武器與遮擋依據，查左右、腕肘肩、握持與刃柄軸。逐格／連播再查地面／pivot、世界位移責任、非等速時序及銜接。未知／正確遮住的部分不判PASS。
8. 各步寫目的、輸入hash、實際動作、改善／不足與下一輪理由；凍結後只追加amendment。沿同一viewer選實驗與階段，機械、AI、作者接受／發布各自獨立。只有實測新發現才續寫U日誌。
9. 依R003使用者回饋，未來覆核須明列臉部結構：依視角、頭部傾斜與表情檢視五官相對位置及輪廓扭曲，不能只因有完整頭部就通過。透視不等於五官必須左右對稱；不可用鏡射或變形消除失真來補算原圖合格。明顯缺陷先標出，不以這些未接受素材擴方向／動畫。此檢查項尚未經新實驗驗證。

10. 遮罩合成先做原樣回貼及已知診斷色；兩條路各自比固定expected，再直接互比。R004發現此版本L8解碼白255變0.996108949，RGB等值遮罩才為1；保留舊FAIL與編碼衍生，以新四校正精確通過，不放寬門檻。此結果限定當輪decoder，不當所有版本定律。
11. 原Luna會話若為唯讀，root保管派送與授權收據，reader只讀同一份驗過SHA的source。可重讀的授權不是原子消耗；root只派送一次，完整turn內所有reader與host事件都計數。R004一次路徑輸入失敗、一次產圖前權限失敗分別保留，不混成模型品質失敗。

R003已完成兩次SDXS CPU單步工作流、原生512²圖與精確請求／輸出紀錄，兩張被退回。Windows venv啟動器不等於真正監聽服務的worker；後續資源監測須先核listener／子程序身分，分開每次RSS觀測、private／commit與OS生命週期峰值。R003原RAM收據追加更正，不回寫。

R004依imagegen技能以原Luna對整圖／頭頸裁圖各取得一次編修回圖，兩個最終512²合成遮罩外各0/259654變更。[實際結果](research/experiments/R004/RESULTS.md)與[逐步流程](research/experiments/R004/WORKFLOW-A03.md)保留三次影像工具請求／兩回圖、8校正＋2合成、原生回圖與固定映射。Luna編修與Comfy純合成是不同路徑；像素保護不等於模型精準或美術接受，原手與道具缺陷仍在。輸入窗口與有效臉部取樣密度耦合，每組一張不判穩定勝負。

2026-12-18追加[作者接受](research/reviews/OWNER-20261218-01/decision.json)：兩張最終修臉效果2/2可接受，A輪廓較深、B較柔的觀感均保留，沒有選定勝組。不能將這一對的接受率推成長期成功率，也不把東西方比喻當族裔判定或新的生成硬條件。文章接受與發布另列。
