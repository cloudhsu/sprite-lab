# 骨架引導整圖實驗：tools

只放此 Lab 專屬工具；未有實作時不表示可執行產圖。

遵循根目錄 LAB_GOVERNANCE.md。新 Lab 的初始目錄不代表實驗已執行。

`export_pose_atlas.py`保留歷史atk01的固定八格／745ms／F08copyF01語意。`export_action_atlas.py`是新動作的opt-in無損匯出器，不呼叫產圖：輸入具名raw與SHA、grid、原生cells、各曝光source/duration_ms及once/loop；所有未用窗也保留，輸出目錄必須不存在。不依bbox裁切、不縮放、不置中，只有recipe明示才重用來源。

可重現的實際recipe見`evidence/planning/EXPAND-8X8-20261202/retained-atk01-recipe.json`。它使用既有R011驗相容性，並非新idle人物成果；新idle呼吸姿態仍須生成與美術檢視。先前與修後收據分開保留。新動作每批產圖仍須獨立契約、原Astra預審與active hold內的精確allowance。

標準測試：`python -X utf8 -m unittest discover -s sprite-pose-lab/tools -p test_export_action_atlas.py -v`。另在`python -O`配置驗證損壞APNG仍拒發成功收據；Windows大小寫、未用窗及裝置檔名在寫前攔截。
