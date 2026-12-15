# R004 工具邊界與追加實作紀錄

文件ID：PIXEL-R004-IMPL｜v1.0｜2026-12-15｜實驗實作，非量產工具。

使用者明示「試試」授權本輪正面對照。原Luna健康檢查確認built-in可用，未讀API key；原Astra preflight-v2只核准兩個具名job，一組一次。舊Pose API額度沒有沿用。

重用 `pixel_paint.apply_operation` 執行局部格點修繪、既有crop checker檢查輸出；現有R001處理整張動作圖集、R002/3從空白畫布重播指令，沒有「靜態外部參照→可追溯共同縮格→只改指定ROI」入口。因此新增 `reference_pixels.py`，僅服務R004；它不是已驗證的通用生產工具。

派送前Astra發現claim／wait終端／hold備份三缺口，root修正並以5個標準unittest覆蓋。原candidate和wrapper保留，新candidate-v2／function-call-v2／preflight-v2才是實際派送版本。原hold維持active，只加具名hash allowance，結束要恢復原bytes。

root後續靜態檢查發現原收圖regex可跨過同一句output_hint中的兩個磁碟路徑，可能拒收合法產物。沒有更動已核准的派送檔或再呼叫模型；另加 `collect_reference_artifact.py`，仍調用原verify與same-cell終端解析，再用不可跨磁碟分隔符的parser讀唯一完整路徑、原位元組複製、核SHA。這是root收圖修正，未使用原collector去製造失敗記錄。所有原始提示詞與呼叫保持不變。

`game-art-pipeline` 及其2D細則作檢查依據；目前樣式表明示未選定，這輪只交可選候選，不能推成量產風格。既有身份圖只管身份，Q版比例及細節是探索草案。靜態fit不能套到動畫逐格。未知的握柄細節不判PASS。根evidence技能蒸餾本輪尚未輸出。
