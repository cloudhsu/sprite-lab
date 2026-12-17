# A05 派送與可重讀收據的區別

`source-export.json` 由root排他建立，是讀取已驗證source的授權，不能在唯讀reader第二次讀取時原子消耗。不能把它描述成事前阻擋一切重播的機制。

本輪root使用 `audit_face_dispatch.py ticket --job ...` 排他建立唯一派送intent，綁定原Luna session、claim／lease／candidate／preflight／loader／source SHA。root只送該具名回合一次；transport失敗或不明即停止，不重派。

Luna完成後，root先執行相同工具的audit，計算該claim後所有相符reader執行（含失敗）和所有host image events，必須各只有一次、同一完整回合且成功。之後才跑原collector驗exactouter、reader資料流及host內容；A完整收存後才允許B。任何額外呼叫需計分母，不能只取成功事件。這是本輪明確流程門檻，不假裝reader本身具一次性消耗能力。

這份追加沒有增加影像或graph預算。原A01工具失敗1、A02派送／reader失敗但影像工具0、原B01/B02未派送均保留。
