# Sprite Lab 工作規則

先讀 [LAB_GOVERNANCE.md](LAB_GOVERNANCE.md) 與 [lab-registry.json](lab-registry.json)，目錄與系列大主題依 registry。各 Lab 方法及實驗契約另有適用範圍。

- 按 Lab 保存 experiments 與 devlogs；跨方法比較歸 comparisons，共用來源歸 shared。
- 根目錄 `evidence/` 專供技能演化蒸餾案例、來源對照與審查，不放原始研究。原圖、提示詞、圖層、配方、檢查及實驗紀錄保存在各 Lab 的 `research/`，依 registry 的 `research_root` 取用；各 Lab 不再建立 `evidence/`。歷史路徑只做讀取相容，不改寫凍結內容，也不作新產圖目的地的授權。
- 凍結的 experiments/checkpoints/raw/歷史 receipt 不回寫；更正追加 amendment。不得靠換手、縮劍、逐格縮放或重新置中通過檢查。
- 每步保存目的、輸入版本/hash、prompt、原圖、中間產物、輸出、原始檢查、改善／不足、決策與下一步。UNKNOWN 不算 PASS；AI 判讀不代替使用者接受。
- 系列日誌各有獨立網頁；文章、Threads 主文和封面顯示 registry 的大主題，保留各篇子標題。發布狀態依使用者確認，不追蹤發布時間與連結。
- 人手 TXT 是目前文案來源；重建不得覆寫未採納的作者修改。封存、提交、已發布和方法驗證是不同狀態。
- 沿用既有 Luna／Astra 角色會話，不自行建立替代；原 generation-hold 和目的地保護繼續有效。
- 優先用 Git diff 與來源 hash 核對變動；按實際變更執行必要檢查。新 Python 測試使用標準 unittest／pytest，不另建自製測試框架。
- `record_workflow_step.record_event` 函式只寫事件與快照；匯入呼叫後，root 必須明確執行 `sprite-layer-lab/tools/build_stage_board.py` 才刷新進度投影。對外回報網頁狀態前讀回實際輪次／格／階段；CLI recorder 入口已含刷新。
- 快取與程序狀態不進版控；正式資料、失敗、日誌及可追溯收據需提交。提交與推送後讀回實際 ref／內容，據實說明未執行事項。
- 新增／修訂文稿、圖卡及檢視器時，`owner_review.status=NOT_REVIEWED` 應以「作者尚未驗收」等明確未審閱用語表達；UNKNOWN 只描述未觀測的品質。不要把這兩種狀態合併成未知，也不為此回寫既有作者稿或凍結證據。
