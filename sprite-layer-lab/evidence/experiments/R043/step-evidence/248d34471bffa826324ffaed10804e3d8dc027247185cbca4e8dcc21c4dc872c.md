# R043：同畫布導引完成，產圖步驟未回圖

文件ID：LAYER-R043-WORKFLOW｜2026-11-28｜一次工具請求／0回圖；來源與參照效果無觀測。METHOD0.30沿用。

1. 讀AGENTS、Lab規範、registry、現METHOD0.30、R042實測及Astra建議。上一輪有真實原圖／清底／錯長度證據與推送，列PROGRESS。既有64格仍是候選，不能算新方法八方向驗證。
2. 固定R042前三參照、3份保護mask、原BODY清底、全RIGHT／原層配方、位置8/10px及native/canonical alpha40。R042raw僅歷史對照，不重抽控制圖。新呼叫預算1、零retry。
3. 保留F02原3D網格與相機，原刃根投影約[555.32,540.50]、尖[571.67,349.43]。只校準輸入guide到原可見入口[559,533]及尖[574,337]，均勻1.025034倍、旋轉-0.514588度和平移；原投影、矩陣、9頂點全留。
4. 這是meshbasecenter到2D可見guardentry的代理校準，兩者語意不保證同一物理截面，沒有還原3D解剖或縮放模型回圖。det>0、兩奇異值相等，無鏡射／分段拉伸。
5. 複用原三角形Zbuffer，做中性單刃與1px外輪廓，完整斜向根部端面可見。根部四點約x552–566、y529–537；66個顯著像素在明列root遮擋區，非允許區0。只送透明native1254單刃，不送護手疊圖或5倍圖。
6. Astra實看兩native及兩5倍圖，確認兩刃緣進入原護手上緣、沒有第二條分離根部或穿出下方；原3px混色未知保留。這只准選ref4，未放行生成或認證成品。
7. 只替換ref4圖片及角色說明段。前三ref PNG、mask與blade_core逐位等於R042，其餘prompt文字逐字相同，diff留存。替代參考同時改閱讀倍率、人物上下文與輪廓表示，是一個政策bundle，不能分派各自因果效果。
8. 142項標準unittest通過，含3新guide及8既有來源控制。Astra精確核95bind及外test，root加review成96bind；guide與疊圖hash在final匯出denylist。既有Luna會話使用，未建立替代角色。
9. globalhold維持active，只加R043單job一次額度。write-once派送後，Luna核96hash及4refs，原樣執行函式。所有工具指定APP cwd，舊失效預設cwd不更改。
10. 實際turn01a21faf-2d89-75a0-beeb-98af887bfcf9、call_a9e6040fd7c442809e6a49a2d5282c8a，角色gpt-6-luna。服務回HTTP400、moderation_blocked、input階段、violence類別，request6326ab38-6c89-48bd-a626-c80c12e38f9e。沒有output_hint／圖片／raw.png／gui-result.json，沒有重試或改提示詞繞過此結果。
11. root獨立讀同一turn的唯一wrapper字面呼叫及錯誤textblock，核當時hash、4refs／prompt及原函式只有一個imagegen呼叫點。只保存選中事件，不抄整會話／base64。provider未回模型名，imagebackend仍UNKNOWN。
12. 成功取圖用的capture_call/close_hold不能假造raw紀錄。追加capture_no_image及close_no_image，保存selected-no-image-execution；不能把tool錯誤寫成一張失敗原圖。
13. 新增2個標準針對測試，驗no_image列表以外位元保留及重複關閉拒絕。這2項是呼叫後執行，與呼叫前142分開，不聲稱全套144重跑通過。
14. 收回R043額度，原hold前狀態只在no_image_trial_jobs追加R043；completed_trial_jobs最後有圖者仍R042。globalhold active、R043剩0，其他byte不變。沒有調整參照、重送或另換服務完成本請求。
15. 新來源品質、刃根／尖、長度、接縫、三格動作均NOT_RUN_NO_RETURN。A歷史回圖1且幾何退回，B未回圖，不相加作兩張幾何失敗，也不能計0/2美術成功率。
16. 重播校準guide與護手疊圖，原BODY、原64候選與完整部件仍保留。原檢視器只加輸入導引與工具未回圖狀態，沒有新模型來源／新合成或新動畫。
17. 本輪暫不新增L049或六張故事卡：已有輸入工程與工具狀態紀錄，沒有可比較的新模型觀測；不把服務拒絕單獨包成方法結論。待後續有真正可比資料再評估合寫，待稿brief放evidence，不登series、不占篇號。既有48篇／288圖維持。
18. 研究繼續，但不為繞過本次服務審核而變更此請求。後續可獨立處理既有圖層的透明邊緣／肩臂接合與回放；本參考替換的效果仍保持未知。工具狀態、來源品質與使用者接受分欄。

```mermaid
flowchart TD
A["同mask／前三ref；guide矩陣可重播"] --> B["Astra准guide與一次精確封包"]
B --> C["142呼叫前測試，96bind"]
C --> D["唯一工具請求：input moderation400"]
D --> E["0回圖；追加no-image證據與關額度"]
E --> F["B品質／參照效果無觀測，暫緩文章"]
```
