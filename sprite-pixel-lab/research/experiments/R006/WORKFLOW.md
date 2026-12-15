# R006／R007逐步工作紀錄

文件ID：PIXEL-FRONT-COMPARE-WORKFLOW-001｜v1.0｜2026-12-15｜狀態：方法對照與X006本機草稿完成，作者尚未選定新方法。上一階段A／B範例日誌先提交7cb46705並核對遠端；本輪不覆寫那批文圖。

1. 使用者要求繼續比較其他方法。固定其先前偏好的B raw（SHA256 `1e47753b5ef784991ecd1c8e86a7cd9c0d8a10856c63834a122062353a993104`）、B/P1色盤與站姿。原pixel_tools_research會話只讀分析後回報無可靠單一原生格距，記UNKNOWN；沒有寫圖、讀key或產圖。沒有將NEAREST稱為網格還原。
2. 原始研究依registry在pixel/research。R006先凍結contract，0模型呼叫、固定畫布／crop／origin／palette／alpha，只換BOX和NEAREST，各一張、無修圖。BOX先重播到與R005 B/P1逐像素相同。NEAREST相對改1580個RGBA像素，含43個alpha變化；眼區藍點2→4不算解剖或眼神通過。
3. R007獨立凍結contract，root AI以B為視覺參照，原生語意形狀全部重新安排。從空白128²經pixel_paint畫點／線／多邊形，A01為102操作／10層，保留色塊、明暗、細節、各層和final。不把PNG匯入、量化或逐像素複製稱為重畫。幾何也改了，所以不混入R006單因素。
4. root檢查發現Pillow paste將origin list擴為bbox，以及NEAREST收據沿用了來源resampling=BOX欄位。R005／R006均追加amendment，明列實際origin [44,16]、size [39,100]及真正取樣器；PNG與舊receipt不動。原Astra獨立重算兩組與輸出吻合，指出BOX較連續／NEAREST局部較醒目但指緣髮梢較碎。
5. 原Astra認為R007初稿握柄像皮膚橫搭柄頂。root依預算只做一次具名局改，先凍結revision-A02-contract，再換右握柄指令。A02為103操作／10層，改15像素，半開ROI [45,74,54,82)外0變動；空左手／腕位／護手／刃與靴不改，A01全保留。Astra再審為部分改善，拳形偏方，拇指與隱藏指掌接觸UNKNOWN；沒有追加第二次修圖。
6. 同一viewer新增三方法對照，能選1×／2×／4×、深淺底、名義地面y116／pivot，查看原生重畫各階段、103操作來源和10層；轉換組切階段時保持同一底稿並明說不是繪製階段。BOX是舊B/P1重播基準，新NEAREST／重畫未繼承作者接受。圖卡與網頁標記不燒進透明final PNG。
7. 機械QC覆蓋兩取樣圖及重畫A01／A02，共4個唯一PNG；8次crop-checker呼叫、16次file-mode掃描皆無旗標／錯誤。重播與存檔圖層重組逐像素一致。這些結果只證明量測項，不判美術接受。
8. 標準unittest第一次在restricted token的OS temp、第二次在workspace temp都遭WinError5，setUp／cleanup共44錯誤，未當產品失敗。第一份回傳被工具截斷，僅保留可得診斷／chunk ID；第二份完整stdout/stderr存checks。相同22項、未改測試邏輯，以正常權限執行token通過，精確exec回傳保存unit-tests-A03。沒有把換temp的嘗試寫成已解決。
9. X006依technical-case-content-generation及Muse三段格式成稿，1 TXT含FB／Threads／IG及6張PNG，文圖同層。真實對照、重畫階段和握柄失敗／修訂皆入圖，另有清楚標示的流程示意。原Astra核12份來源和公開7檔hash，可作未發布草稿。原35份作者文圖hash保持。網頁6篇／36圖，新稿三平台皆未發布，搜尋與5個複製按鈕及390px版面核對通過。

本輪沒有呼叫Luna或其他產圖模型，原generation-hold SHA仍與R004關閉時一致。render時間可讀，整個AI設計工時UNKNOWN；不從零產圖或短render時間宣稱零成本或總成本勝出。尚未做四向／八向動畫，也未將原B比較偏好變成這輪美術接受。

接下來先讓作者比較三種處理的成品。語意色群、可靠網格重建及專用像素模型仍待新契約；R007這輪局改預算已用完，不繼續微修到看似通過才交付。
