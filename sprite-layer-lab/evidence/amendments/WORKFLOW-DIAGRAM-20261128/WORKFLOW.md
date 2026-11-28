# 流程閱讀器更正：SVG存在不等於流程畫完整

文件ID：WORKFLOW-DIAGRAM-AMEND-20261128｜2026-11-28｜root實作及驗證，既有Astra唯讀覆核｜工程閱讀器更正，不是新增精靈圖生成試驗。

原165份註冊Markdown含60個Mermaid區塊。舊解析器只認獨立一行的帶引號方框節點，遇到同列節點與箭頭時，會把整列誤收成一個標籤；13圖漏掉節點。R047原本9節點8箭頭只變成1框，先前只驗SVG存在的檢查因此不足。原renderer、60圖調查與R047-before.svg保存在before。

1. 保留原程式和來源registry/hash，修引號節點擷取及移除標籤後的邊解析，串接箭頭用overlapping搜尋保留兩邊。原Markdown與所有精靈RGBA不修改。
2. 先加5項標準unittest，包括實際凍結R047的9節點／8端點、同列、串接、獨立宣告、跳脫及中英換行。
3. 原Astra唯讀發現整行%%註解可能變成假節點／假箭頭。先新增測例重現失敗，保留comment-regression-before.json，再於解析前排除整行註解，保留label內%%。
4. 初次實際瀏覽器發現3個文字框超界，已連同當時通過的結構／測試存history/v1。換行收窄後全60圖邊界0超界；再保留v2並改善短英文詞不拆開，增加第7項回歸。
5. 最終7項標準unittest通過。原60圖逐一核節點與端點，13圖修正，165份原MD hash全相同。這是目前註冊圖語法的結構核對，不宣稱完整Mermaid語言支援；手寫回歸與實際瀏覽器提供另一路證據。
6. Chrome以原生字型量測60圖、398節點與343箭頭，文字全落在節點內。R047實際9節點／8箭頭另截圖，沒有只截上方表格充作圖形證據。
7. 補強公開的NOT_REVIEWED用語規則：作者尚未驗收是已知狀態，不能與未觀測live品質合併成未知。R047原C001124檔不改，以AM001與現行閱讀版呈現更正；L051卡5/6原版與修版都留history。
8. 本修復沒有模型呼叫或新角色，沒有新增方向候選，也沒有改研究數值。NE來源政策的美術結果及L051故事維持獨立；此工具教訓保留技術紀錄，暫不另占篇號湊文。

實際來源與檢查：before/survey.json、renderer-unit-tests.json、comment-regression-before.json、corpus-after.json、browser-structure.json、R047-after-diagram.png；最終程式是tools/build_workflow_report.py，標準測試tests/test_workflow_flow_svg.py。失敗與中間版本均保留於history，不覆蓋原研究證據。
