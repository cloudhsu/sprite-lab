# R016 逐步流程

文件ID：DOC-R016-WORKFLOW｜版本3｜日期2026-11-20｜維護root｜審查同一Astra｜狀態TRIAL_COMPLETE／ART REVIEW｜美術接受使用者。適用本輪atk01六向肩甲局部修正；METHOD仍0.16。

```mermaid
flowchart LR
 a["1｜綁使用者漏檢與舊版hash"]
 b["2｜分出實際BODY/完整RIGHT與舊甲"]
 c["3｜同格裁窗+3D新甲導引"]
 d["4｜S/SE先試獨立甲與袖座"]
 e["5｜清舊甲、BODY/袖座/右臂/新甲"]
 f["6｜看單肩峰、接合、放大與連播"]
 g["7｜其餘4向與W/SW保留"]
 h["8｜同一網頁、統計、封存"]
 a --> b
 b --> c
 c --> d
 d --> e
 e --> f
 f --> g
 g --> h
```

本輪更正R015把灰甲留BODY並以袖根mask補接的不足；使用者明確要求額外肩甲貼圖蓋在近端袖根上。新來源先保留完整組件，再拆出navy袖座與gray甲面：袖座在近端手臂下，肩甲在袖根上；髮/臉與真正穿過前景的遠端肢體另保護。原身體、手臂、劍和腳不逐骨縮放。裁窗由3D肩點預先定義96×128native，各格4倍到384×512，回到固定1254畫布不依圖bbox重置角色。

舊甲逐區分類：被新甲覆蓋、應回衣料、應透明，不能把舊肩峰全塗navy。正式RGB只用AI來源，3D只作導引/座標；前後原圖、來源、mask、位移與失敗都保留。機器檢查與AI評估不代替使用者接受。先看S/SE高舉與下揮，再展其餘4向。

## 1. 先把回饋綁到修正範圍

輸入為[使用者兩則原話](feedback.json)與R015-V001。使用者沒有提供逐格清單；「S、SE、N、NE、E、NW各八格」是root對需求的製作範圍解讀，不是48筆使用者獨立缺陷。W、SW明確保留。原R015已封存，不回寫；新舊圖以來源hash及配方連接。R015先前的代理審查漏掉接合問題，不能作為本輪通過證明。

輸出：[凍結試作契約](contracts/production-v1.json)、[技能與工具來源收據](contracts/source-receipt.json)。改善是把接合及疊放順序列成真正要觀察的結果；不足是尚無使用者逐格接受，亦沒有把本輪變成普遍人體正確率。

## 2. 從真正來源分出身體、右臂及舊甲

以`prepare.py`重播原配方，分離BODY與完整RIGHT；不把已被身體遮短的可見臂當作全臂。固定1254畫布及pivot，工作量測使用512尺度。每格的`inputs/<方向>/Fxx/`保存原BODY、RIGHT、舊甲核心／清理mask、髮臉保護mask、3D支撐mask與深度資料。舊甲從實圖藍灰色連通區定位，不能從「RIGHT」檔名推定解剖。

NW/F02等格缺乏可見舊甲色塊時，準備步驟曾停止；[記錄](checks/prepare-NW-A01.md)保留。修正為空mask＋UNOBSERVED後繼續準備，沒有虛構可見肩甲，這次停止不是產圖失敗。

## 3. 先固定裁窗，再做線稿／色塊導引

由共用3D肩點事先設定每格96×128工作裁窗，放大四倍至384×512。每向七相位排成4×2；第八格留空，F08精確沿用F01。`contracts/layout-<方向>.json`保存來源圖hash、肩點、裁窗左上與預期頭點。回貼只用這些座標，不以新圖bbox自動重置角色。

每次真正送入三張有序參考：洋紅人物輪廓＋肩甲／袖座目標、同位置的實際角色裁圖、完整3D甲片角度。第一張提供姿勢位置，第二張提供畫風及衣領接合，第三張只提供立體角度。輸出RGB不含3D層。原線稿／色塊與各層仍可從統一viewer檢視。

S先試v1；Astra指出其他向的袖座導引太矩形，於其餘五向尚未呼叫前改為v2窄曲帶。原v1導引、prompt與inputs在`history/guide-v1-<方向>/`，實際呼叫使用各attempt當時的`inputs.json`及hash，不以新版提示詞覆寫已送出的S。

## 4. 同一Luna只產肩甲與短袖座

每向一次、七相位來源格。實際提示詞、wrapper、request、事件、response、execution及raw在`attempts/R016-<方向>-PAULDRON-A01/`。使用同一既有Luna session，請求的協作模型是gpt-6-luna；實際影像工具是image_gen，底層影像模型未公開，記null。不能從Luna名稱推定影像模型。呼叫次數、回圖、無圖、採用與美術問題分帳。

S、SE完成實圖複核後，[Astra准許其餘四向來源試作](reviews/ASTRA-S004-SE003-actual.md)，相應hash綁定於`contracts/preflight-N-NE-E-NW.json`。這是內部避免盲目重試的作業約束，不是新增使用者核准關卡，也不等於四向成品通過。

## 5. 清舊甲，再將新甲蓋在袖根上

`compose_caps.py`先保留完整新來源，去除洋紅context後拆成灰鋼甲與深藍袖座。舊BODY甲片核心擴及同一連通片的中性亮面及墨緣；保護實際頭髮／臉。回衣料只從同一BODY真正深藍衣料最多14個工作像素內取RGB，每一筆來源／目的座標都在`BODY-old-cap-cloth-restoration.json`。不以平塗矩形補胸，不移骨架，不縮短手或劍。

正式順序為：遠臂 → 清理舊甲後的BODY → 短袖座 → 前臂來源 → **新獨立肩甲**。新甲只壓近端袖根；臉髮及必要的前景交叉另檢查。所有實際參與的source、mask、裁窗、paste_xy、順序及hash在逐格JSON。完整source與被裁scope的派生層都保留。

最後在1254畫布建立明確局部修正mask：mask外直接保留R015原RGBA，mask內以既有`compose_locked`重播有序圖層。這使肩甲之外的劍、身體、腳、地面基準與位移可逐像素驗證。W、SW原PNG整份複製，另驗證byte hash一致。

## 6. 合成演化與失敗沒有丟棄

| 合成版本 | 實際結果 | 後續選擇 |
| --- | --- | --- |
| S-V001 | 新甲可覆袖根，但F02舊低肩甲轉成過寬深藍凸布 | 保留成圖及配方；先改清理，不再產圖 |
| S-V002／SE-V001 | 縮限舊甲回填範圍後，胸側被清出直角透底；BODY仍有亮銀殘弧 | 拒選；Astra按同座標放大指出S/F02、SE/F02/F03，不能以機器區外0變更稱為美術通過 |
| S-V003／SE-V002 | 擴中性亮面舊甲mask，恢復完整AI袖座 | 清殘甲有改善，胸側的嚴格衣料邊界仍不足 |
| S-V004／SE-V003 | 恢復必要胸側衣料；S/F02只對有記錄的外側凸布作有界trim | Astra確認三個透底缺口已閉，高舉與主斬能讀成單一肩峰；S/F02小尖角、SE深色斑仍REVIEW |

以上各版使用同兩次S／SE原始產圖，**不是七次產圖呼叫**。各版保留當時`compose_caps.snapshot.py`，避免今日程式被誤當舊版配方。S/F02 trim在[獨立契約](contracts/outer-cloth-trim-v1.json)，只交集舊甲mask，不把整個缺口框填滿。[同座標新舊比較](checks/S004-SE003-joins-before-after.png)。

## 7. 其餘四向各自看實圖

N、NE、E、NW依同流程製作。新向不能只靠S／SE的成功推定正確；需各自看低持、高舉、前斬、主斬與隨揮的肩峰、袖根及髮／身體遮擋。NW原遠肩不可見時保持UNOBSERVED，不能強迫整片灰甲露出。實際選版與限制在完成後的`contracts/selected-directions-v1.json`及Astra逐向審查，尚未完成項不預填通過。

## 8. 同一網頁、技術檢查、統計及封存

統一viewer增加資料版本，保留修正前圖、完整肩甲、袖座、舊甲mask、修正scope、原線稿／色塊及3D視圖。每向維持八格與745ms節奏；F01與F08同一PNG。最終另輸出固定4×2原生圖集和APNG。

技術驗證量測配方重播、圖集裁格、APNG時間、48格scope外RGBA、W／SW16格byte相同、guide正式讀取0及cap在arm來源之後。機器crop／alpha旗標保留並實看，不把機械PASS當肩峰美感通過。統計分原圖呼叫、合成版本、機器問題、root／Astra發現、真人原話與正式接受。

結輪後在C001保存全輪檔案清單及當前權威／viewer快照，逐檔回讀hash；R008至R015既有封存重新核對。後續討論另輪追加，不改原始prompt、raw或舊缺陷結論。本輪尚未修改或匯出Skill。

## 實圖結果促成的後半段演化

初版裁窗只解決座標傳遞，**沒有保證模型在裁窗內畫對位置或朝向**。以下按實際發現追加，前面是初始流程，不回寫成一開始就知道答案。

| 實際發現 | 改什麼／結果 | 證據 |
| --- | --- | --- |
| N/F04、F05新來源有亮洋紅邊 | 用R015既有同部件4px內乾淨RGB規則，限定兩個已觀察小ROI修色，alpha／形狀不動，N-V002保留 | [N實圖](reviews/ASTRA-N-actual.md)、[後續確認](reviews/ASTRA-NE-actual.md) |
| NE/A01畫在對側肩，不能以平移修朝向 | NE-V002保留整片平移診斷；F01–F04細帶仍朝外，拒選。A02移除整人及對側肩參考，只給RIGHT甲面、孤立目標及角度；一次定向重產 | [錯側與平移](reviews/ASTRA-NE002-E001-actual.md)、[A02預檢](reviews/ASTRA-NE-A02-preflight.md) |
| NE/A02方向改善但放大且帶白陰影，alpha最小值1 | raw照原樣保留；用其真實墨線封閉輪廓隔離背景，依七格量測凍結共同0.5等比尺度，保存隔離mask與縮放／位移；不逐骨fit | [初始選源與量測](contracts/source-selection-v1.json)、[後續採用](contracts/source-selection-v2.json) |
| E/F03來源金屬是圓弧，卻被局部mask截直 | 保留完整金屬component外緣併入修正scope；F01/F04/F07只恢復已觀察內側衣料，E-V002可保留 | [E/NW實看](reviews/ASTRA-E002-NW002-actual.md) |
| NW小來源圖有非零paste_xy，首個合成版本尺寸假設錯 | NW-V001停止，不能算完成；將每層先按原paste_xy投到1254畫布再套scope，NW-V002繼續實看 | [停止與修法](checks/NW-V001-stopped.json) |
| NW-V002按3D肩點貼成雙遠甲／後頸第三甲；NE-V003清舊甲又挖上背 | 改以**真正人物圖的甲面與袖根**登錄，完整新source保留；原BODY、髮、頸遮住實際不可見部分。NW依逐格實看seed，NE依完整BODY右甲；保留重合的原甲底與原衣料，不強制挖掉可信像素。NW-V003／NE-V004可保留，仍有墨邊／雙銀邊STYLE REVIEW | [NW實圖肩位契約](contracts/NW-actual-far-cap-v1.json)、[NW結果](reviews/ASTRA-NW003-actual.md)、[NE結果](reviews/ASTRA-NE004-actual.md) |
| NW呼叫回圖卻被worker寫入N舊路徑 | 原execution的raw_exists=false及錯誤response不改。依兩次各自exact-call artifact核hash，取回NW並恢復N原raw，沒有重產；另將既有raw暫設唯讀保護，完成後驗hash並恢復原模式。dispatcher加本次唯一目的路徑首尾提示 | [交付錯誤與恢復](checks/N-NW-raw-delivery-recovery.json)、[保護恢復](checks/raw-protection-restored.json) |
| R016-V001機器抓到NW/F05、F06新增小碎片 | 每格只移除9＋4＝13個新增component像素，原主輪廓RGBA零異動；保留V001與NW003，選NW004組成R016-V002 | [精確清理](checks/NW-new-stray-cleanup.json) |

最終[選版v2](contracts/selected-directions-v2.json)是本輪實際採用；不把初始「所有舊甲都清掉」誤寫成最後每向相同規則。**金屬在近端袖根之上**是共通約束；該相機下頭髮、頸／胸與遠肩的可見性要依實圖處理。各版本真正可精確重播的是保留的逐格source／mask／paste配方；當時driver snapshot、選源v1/v2及定位JSON也一併保留。
