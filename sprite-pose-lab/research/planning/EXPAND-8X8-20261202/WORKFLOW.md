# 全動作八向：基礎流程與覆蓋表

文件ID：POSE-EXPAND-WORKFLOW-001｜版本1.0｜2026-12-02｜狀態 基礎實作／尚無新動作產圖｜分類 內部研究｜維護 root｜審查 原Astra。

S01：從2ee4d976現況讀治理、registry、pose方法／最新實驗和既有action catalog。追加R011作者「大致沒問題」回饋與具名raw SHA，不回寫凍結資料，不解讀為逐格或全方向接受。baseline.json保存原catalog、R011 inventory與active hold hash。

S02：原Astra沿既有會話唯讀評估64段擴展、試案格數、原製作順序與停止條件。建立action-production.json的8×8槽：atk01八向已有診斷，其餘56槽未產製；各動作具自己的循環、相位和來源格提案。新增pose擴展閱讀文件，不改layer動作目錄。

S03：發現原匯出器硬式8格／745ms／F08copyF01，不能直接套idle或hurt。保留原工具及所有snapshot，另新增顯式recipe匯出器，支援獨立cell與曝光數、一次／循環、未用格保留，無逐格位置或尺度修改。

S04：標準unittest用明確synthetic小格驗三來源四曝光、四格hurt單次、相鄰hold、錯誤來源／時長／grid／hash零輸出、舊目的地保護。測試圖僅驗軟體，不是新idle或hurt人物成果。另用R011已存raw作八格相容性重播，新output放runtime，逐像素／時長和原選格及PNG bytes比較，不呼叫模型。

S05：沿同一viewer加入動作選擇與64槽覆蓋表。未製作動作不提供佔位人物或播放；可以切回原atk01、新舊同格、原生F08、淺深底與地線。R011當前作者回饋用新增來源顯示，原AI未知與原生歷史接受計數不改。

S06：刷新同一流程HTML，檢查8動作／64槽、7個未製作動作的禁播與清圖、atk01回切／原生對照、手機寬度。完整檢查與原Astra整合意見追加於本目錄，未做的項目不填PASS。

S07：下一個人物試驗先準備NW atk02／03的6／7姿勢與連段接點，idle僅並行站姿錨點。這份擴展表不是image-call preflight；本階段新產圖0，沒有新圖、沒有新動畫美術接受，沒有恢復layer產圖。已有八向可以帶缺陷保留作研究基準，但不當正式整包交付。

S08：原Astra整合覆核發現Windows大小寫／未用窗名碰撞、assert在-O失效、未製作方向回落已製NW三項風險。來源ID與實際全檔名casefold核唯一、拒device與保留前綴，APNG查核改明確raise；新增負例測試，7項在normal及-O均通過。新exporter再核18PNG byte-identical，A02收據追加。viewer按action+direction保留空方向，owned-tab記憶體fixture模擬僅NW有圖，點SE仍SE空畫面且禁播；實際production仍8診斷／56未製。原A01檢查收據保留，不重寫成後修版本。

S09：作者追加idle須看得出站著呼吸，另存原話。三來源A吐氣末／B過渡／C吸氣峰，先試A-B-C-B、2秒非等速循環；這是新美術提案，不是已產圖或生理量測。胸廓／肩背衣褶須變，腳與root固定，不用整人平移／晃頭代替。看不出就加來源格。原Astra另指出無version的N深連結會選最後W版本；已改先按指定方向槽的selected_version解析，追加A03導航檢查。
