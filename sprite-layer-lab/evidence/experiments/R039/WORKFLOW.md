# R039：保住幾何，刃內材質仍退回

文件ID：LAYER-R039-WORKFLOW｜2026-11-28｜狀態：真實1call／1raw；材質候選退回，原F02保留。

1. 讀R038凍結結果及ART_BRIEF0.2，保留俐落輪廓與兩階陰影目標，不為配舊柔格便模糊F03。R026全臂手劍與R027拆件曾失幾何，因此只試F02可見刀身內部材質。
2. copy14來源／hash，含原F02及六層配方、共同F03B／F04、R038115檔C001、舊失敗評估、METHOD0.27、ART_BRIEF、actors與hold。保留原完整RIGHT／source_cells鏈，不聲稱重建被手遮住的柄。
3. 沿用原Luna會話唯讀健康檢查。工具可用、hold active，最新turn_context實為gpt-6-luna；底層影像模型未公開。舊defaultcwd失效，全部工具指定APP工作目錄，不改設定或換角色。
4. Astra先看未標記原圖，鎖F02內區六點多邊形與F03B純刀身8×13材質窗。Pillow含邊界填法得1988px，source alpha241–254；基底RGBA等於最終圖，其他五層在mask alpha全0，原六層精確重播差0。
5. 生成四份實際參考：原F02、同座標白色editmask、真8×13鋼材NN放大32倍、原F02刀身／護手近景NN3倍。提示詞逐字保存，要求原1254畫布與幾何保留、僅刃內材質，0retry，1call。
6. 先實作純RGB替換，來源alpha與mask外RGBA均保留。獨立原配方在新透明畫布重組；patchPNG只供看RGB區域，不能用一般alpha-over直接蓋回而重乘alpha。標準unittest先121通過。
7. Astra精確預審v1核48bind，但抓出兩項實作問題：候選會沿用舊finalhash／readlog；整圖minAlpha1被誤判為不透明且略掉原圖區外統計。此時0call，未安裝額度。
8. 保留v1全部48bind與外部測試、source-crosswalk及原proof；不回寫歷史收據。修正為建立新候選操作欄位，父recipe只歷史引用，PNG後填真SHA／六層log；全圖透明請求符合度與mask內180門檻分開。追加解釋契約與兩個回歸case，123標準測試通過。
9. Astra複審v2的54bind與外test、四refs／mask未變，准一次。root生成55bind最終preflight，只加單job有界額度，hold仍active。write-once guard通過後，既有Luna精確執行function-call.js一次，未重試。
10. 實際turn為01a21f1f-988e-7e22-8a0f-95763828f24f，raw1254RGBA、alpha0..255，SHA219ba732225fbae42be12361c59071817652185a2956bdccfc43b30532e07f75。先核literalcode／packet、唯一完整output_hint artifact與raw逐位相等，之後才看圖與套用。關閉此額度，剩0，hold仍active。
11. 原raw未改，記mask外80200點RGBA數值變化、全圖57813點alpha變化；這不是80200個人眼缺陷，也不算整張原圖服從。mask內candidatealpha最低250，通過事前180資料支撐門檻；原alpha241–254仍原樣保留。
12. 只把模型RGB放到原基底1988內區，再用真六層透明畫布重組。實改1987RGB點，mask外RGBA0、全圖alpha0、recipe重播0、guide RGB讀0。新recipe記實際輸出SHA與這次讀層；父版舊repair／finalhash不冒充新結果。
13. 產原生三底、同一刀身裁窗及兩段同後格三格APNG。F03B/F04逐位相同，仍90/140/65ms、單次停末格。原viewer新增控制／候選，實際browser各初播重播，exactsource與舊循環核通過；時間紀錄不是人眼流暢接受。
14. Astra實看raw、候選原生與三底、三組有序靜格。中央新亮紋斷續；下端x553–567/y502–514暗面沿斜線停止，露亮舊底；上端x565–575/y361–371有較輕亮痕。512下接縫較不醒目，但兩版仍有F02寬柔／F03細銳的共同外觀差。局部與三格候選皆退回。
15. root採退回建議，原F02保留，不縮mask／羽化／補畫／追加生成。METHOD0.28只採RGB保護與實際export收據規則；不提升新圖品質或正式權限。下一輪先零生成量三格垂直刃軸的中段投影寬，含同相機3D與估邊誤差，避免把正常投影變細當風格缺陷。
16. 與R038合寫L045：有序鄰格與單次時長讓問題可定位，但範圍保護通過並不讓材質合格。文圖採真實來源及退回結果，資料／審查在evidence，文章與六PNG同層且仍草稿。

```mermaid
flowchart TD
A["同F03B/F04；F02只試刃內材質"]
B["Astra先標1988內區與8×13材質參照"]
C["v1兩實作缺陷修正；123測試／v2准1call"]
D["Luna一次raw；完整artifact核對"]
E["只取RGB，原alpha／外部保護；六層重播"]
F["Astra：端部接縫與斷亮紋，退回"]
G["下一輪先查投影寬度"]
A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
```
