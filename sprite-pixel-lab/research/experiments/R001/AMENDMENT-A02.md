# R001 追加檢查與原生顯示修正

2026-12-15｜不改原 contract、run_r001.py、result、variants 或 native/ 留存。

原 Astra 設計覆核確認濾鏡是轉換唯一變因；另發現 native A01把A放深底、B放淺底，不適合直接判斷輪廓優劣。原native/只保留為渲染煙測。新增 pyxel_player_a02.py，dark/light各做一組兩候選同底的原生畫面，輸出native-A02，逐相位保留。

原R011的攻擊是745ms once；A01 native跑兩圈屬診斷循環。A02單次播放到F08停止，同時網頁預設once，另可明示選診斷循環。两個同底測試各745ms，不算兩段獨立新生成。

contract的名義地面/錨點與所有來源尺寸、時序及轉換參數不變。contact-dark/light.png第一列Source只是原插畫以LANCZOS縮成128²的預覽，不是未變動真值；原始418² PNG仍按契約來源hash保留在Pose Lab。

execute原本將F08相等、二值alpha、結尾來源hash寫成布林，沒有將所有項目當作寫入前拒絕門檻。為保留執行程式hash，增加獨立verify_r001.py，對實際寫出的PNG與來源逐項拒絕不符，全部符合才另存checks/mechanical-A02.json。原result只當原始執行紀錄，機械PASS以新檢查為準。未來新輪應在寫成功收據前做相同嚴格檢查。

本次未增加產圖呼叫、未補畫薄刃／改手別、未移動或重新置中任何格。互動視窗、實機、碰撞與美術接受仍未完成。
