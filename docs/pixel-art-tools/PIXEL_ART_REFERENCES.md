# Pixel Lab：傳統像素風格的遊戲畫面參考

文件 ID：`SPRITE-PIXEL-REF-001`｜版本：1.0｜查證：2026-12-15（Asia/Taipei）  
狀態：官方畫面參考調查；作者尚未驗收，未製作本專案角色。來源及圖像資訊見 [pixel-art-reference-sources.json](pixel-art-reference-sources.json)。

依使用者本次定義，sprite-pixel-lab 先研究 **AI 搭建／操作 pixel 工具，直接畫像素美術**。第一步用同一角色的正面確定像素風格與細緻度；不限產圖模型，後續才依選定樣式做 N／E／S／W 動作，穩定後再八向。本文件是風格選項，不能代替 Lab 方法契約或作者選擇，也不把既有插畫縮小當成已完成原生像素繪製。

這裡的「正面」指角色朝向鏡頭。俯視遊戲的朝南站姿仍有俯視角，和正交立面不同；確認樣式時還要固定這個視角。每項藝術觀察只依本次真正看到的圖，不由 NES／SNES 年代推算色數、sprite 大小或硬體規格。

## 先給作者比較的正面候選

以下是**建議觀看順序**，不是替作者選風格。保留同一白髮劍士的辨識特徵，借用輪廓與色群方法，不複製遊戲角色設計。

| 優先序 | 風格參考 | 實際正面證據與建議用途 | 選擇時的代價／缺口 |
|---|---|---|---|
| 1 | **The Minish Cap：適中細緻、俯視小人物** | [官方 ss04 畫面](https://www.nintendo.co.jp/event/e3/gbasoft/legendofzelda/ss04.jpg) 中央 Link 朝向畫面下方；帽髮、臉、衣服和鞋形成可分辨色群。適合先看白髮、臉、胸甲和靴子在小角色上能否分開。[官方頁](https://www.nintendo.co.jp/event/e3/gbasoft/legendofzelda/index.html) | 這是 E3 預覽，不保證和最終零售版逐像素相同；整張圖 240×160，**不是角色尺寸**。 |
| 2 | **The Legend of Zelda（NES／FDS）：極簡辨識基線** | [官方圓框像素人物](https://www.nintendo.com/jp/famicom/software/zelda1/assets/img/chara_circle_1.png) 清楚顯示正面頭、臉、盾、衣服與兩腳的大塊形狀。適合比較「很少細節仍認得角色」的下限。[官方頁](https://www.nintendo.com/jp/famicom/software/zelda1/index.html) | 這是官網放大並加圓框的展示圖，不能量成原生 sprite；盾牌遮住身體，不是左右手解剖標準。 |
| 3 | **CHRONO TRIGGER：較長身形、更多服裝明暗** | [官方 Steam 王座場景](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/613830/ss_b92c46019720da5518bf69492c1f646f9c67dc29.600x338.jpg?t=1785246249) 有朝向畫面的站立人物，可比較頭、肩、軀幹與腿的分段。[商店](https://store.steampowered.com/app/613830/CHRONO_TRIGGER/) | 看的是 **Steam 現代移植版**，不是 SNES 原始擷取；不能據此宣稱原版色數、像素尺寸或過濾方式。 |
| 4 | **A Link to the Past：俯視短身角色的補充方向** | [官方 SNES 頁](https://www.nintendo.co.jp/n02/shvc/zl/index.html) 有角色與地形、戰鬥色群的小預覽，可補看帽髮與衣服如何在場景分開。 | 本次取得的原官網遊戲 GIF 都只有 128×98；不是乾淨正面立繪。暫不拿它分析手指、精確線寬或訂角色尺寸，選風格前需更清楚的正面證據。 |

CrossCode 本次挑到的畫面是戰鬥與背面站姿；Owlboy 是側視；Chained Echoes 有側向人物及大型機甲。它們列在下表作延伸，**沒有當作已確認的正面標準**。

## 九款實際畫面：按來源世代分類

### NES／紅白機（2 款）

| 遊戲 | 輪廓／色群／陰影／人物比例觀察 | 動作可讀性與本專案用途 | 官方來源與可直接觀看的 asset |
|---|---|---|---|
| **The Legend of Zelda** | 正面展示圖以帽、耳、臉、盾和分開的兩腳形成輪廓；綠、膚色、褐色形成明確區塊，沒有靠細密漸層描述臉。頭部占視覺比重大。 | 極簡正面造型候選。盾會遮住持物側，不能由這張靜態圖判整段揮劍正確率；官網是日本 FDS 系列資料，不把它當所有 NES 地區版本的逐像素同一證據。 | [Nintendo 作品頁](https://www.nintendo.com/jp/famicom/software/zelda1/index.html)；[正面展示 PNG，實測 358×358](https://www.nintendo.com/jp/famicom/software/zelda1/assets/img/chara_circle_1.png)。屬帶圓框展示資產，非原始切圖。 |
| **Super Mario Bros.** | 選取畫面是側向 Mario；帽、鼻／鬍子、伸出的手腳比細部陰影更能辨識人物，角色和大片天空、地面以大色群分開。不同變身不能當成一套固定角色配色。 | **側視用途**：看站、跳的輪廓與背景空白如何幫讀動作；單張不構成時間軸或正面手性依據。 | [Nintendo Mario History](https://www.nintendo.com/jp/character/mario/history/index.html) 的 1985 SMB gallery；[畫面 PNG，實測 552×483](https://www.nintendo.com/jp/character/mario/history/img/games/smb/img-modal-02.png)。圖片包含網站展示外框；同 gallery 的影片註明為 3DS Virtual Console。 |

### SNES／超任出身（3 款）

| 遊戲 | 輪廓／色群／陰影／人物比例觀察 | 動作可讀性與本專案用途 | 官方來源與可直接觀看的 asset |
|---|---|---|---|
| **The Legend of Zelda: A Link to the Past** | 原官網三張小圖能看見俯視角色、階梯／地磚和大型敵人的色群分離；角色遠小於場景與 boss。解析度不足，不對眼睛、手部或色數作細部判斷。 | 看角色和環境的尺度關係、攻擊所在空間；正面精繪候選仍待更清楚畫面。 | [Nintendo 原 SNES 頁](https://www.nintendo.co.jp/n02/shvc/zl/index.html)；[場景 A](https://www.nintendo.co.jp/n02/shvc/zl/zl_ga.gif)、[B](https://www.nintendo.co.jp/n02/shvc/zl/zl_gb.gif)、[C](https://www.nintendo.co.jp/n02/shvc/zl/zl_gc.gif)，三圖皆實測 **128×98 GIF**，是網站預覽。 |
| **Super Mario World** | 選圖的騎乘輪廓把白帽 Mario、綠 Yoshi 與披／身體形狀分開；外緣深色和內部較亮色塊有助角色從樹林背景跳出。頭、鼻、帽子仍明顯。 | **側視用途**：看騎乘／跳躍時多個肢體與配件如何保留輪廓；不是四向角色比例模板。 | [Nintendo SNES Classic 作品頁](https://www.nintendo.co.jp/clvs/soft/mario_world.html)；[Mario History](https://www.nintendo.com/jp/character/mario/history/index.html) 1990 gallery 的[畫面 PNG，實測 552×488](https://www.nintendo.com/jp/character/mario/history/img/games/world/img-modal-02.png)。有展示外框，影片為 3DS VC，不能把整圖當 SNES 原生 sprite。 |
| **CHRONO TRIGGER** | 王座場景中的站立人物有可區分的頭、肩、衣服下擺與腿，明暗讓衣褶分段；另張戰鬥圖可看背面橘紅髮、衣服及隊友輪廓。相較前兩款正面候選，服裝細節更多。 | 正面比例／衣服細緻度的較高選項；戰鬥截圖另用於群體及特效可讀性，不能由單張推得實際逐格數與動作時間。 | [Square 官方移植公告，第1頁](https://www.jp.square-enix.com/company/ja/news/pdf/f68ae2fcc47ed772bdd2459fe089ac55.pdf) 說明原作為1995年 SNES 作品；實看[Steam 現代移植版頁](https://store.steampowered.com/app/613830/CHRONO_TRIGGER/) 的[王座圖](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/613830/ss_b92c46019720da5518bf69492c1f646f9c67dc29.600x338.jpg?t=1785246249)／[戰鬥圖](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/613830/ss_0e2d9f93550aa58ec19e3163d120fa6fa4b88189.600x338.jpg?t=1785246249)，皆實測 600×337。商店明說 graphics 已更新，因此只作風格觀察。 |

### 後期 GBA／現代 pixel art（4 款）

| 遊戲 | 輪廓／色群／陰影／人物比例觀察 | 動作可讀性與本專案用途 | 官方來源與可直接觀看的 asset |
|---|---|---|---|
| **The Legend of Zelda: The Minish Cap（GBA）** | ss04 的小人物仍能分辨帽髮、臉、衣服、鞋；樹冠有較密的分群明暗，但角色輪廓與地面保持區別。是俯視短身形，不是自然人體比例。 | 第一輪正面細緻度的優先候選；另張火焰場景只能看持物與遮擋，不能當連續動作驗證。 | [Nintendo E3 預覽頁](https://www.nintendo.co.jp/event/e3/gbasoft/legendofzelda/index.html)；[ss04](https://www.nintendo.co.jp/event/e3/gbasoft/legendofzelda/ss04.jpg)，實測240×160。JPEG 壓縮與 E3 版本差異要保留。 |
| **CrossCode（現代）** | 戰鬥圖用亮藍／白特效從深色地面跳出；沙漠圖有細密山壁陰影，角色背面的藍髮、上身和腿分段仍能辨識。美術密度不只來自人物。 | **背面、場景、動作特效用途**；特效會遮住角色，不能憑亮光判武器手正確。尚未選定可用的乾淨正面圖。 | [Steam 官方商店](https://store.steampowered.com/app/368340/CrossCode/) 自述 SNES-style；[戰鬥圖](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/368340/ss_7fecc64f6470652a1464371fa9e7a767a84fd95d.600x338.jpg?t=1788522282)、[背面沙漠圖](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/368340/ss_d3a31c9e26a7621d70e7d6b70bacca187d48d13c.600x338.jpg?t=1788522282)，皆實測599×338。它是現代遊戲，SNES-style 不等於遵守原機全部限制。 |
| **Owlboy（現代）** | 圖中飛行人物的雙翼／披羽向左右展開，和巨大石雕背景分開；羽毛、岩壁採更密的亮暗塊。頭身與飛行配件關係比臉部點數更顯眼。 | **側視輪廓、飛行與攜帶角色用途**。本次只看一張，不宣稱已驗證動畫弧線或全方向適用。 | [Steam 官方商店](https://store.steampowered.com/app/115800/Owlboy/)；[洞窟畫面](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/115800/ss_bc3d33f0f888e90feb0d5c884b7e66b2a5685804.600x338.jpg?t=1793528438)，實測600×336。不是俯視正面立繪。 |
| **Chained Echoes（現代）** | 選圖中小人物、巨大獸體和背景山壁有不同密度；角色髮、衣、鞋仍由成組色塊表達，對話框大頭像的細緻度和遊戲內小人物不同。 | **場景密度與比例分工用途**；不能拿大頭像要求小人物同等臉部細節，也不能把側向對話站姿當正面樣板。 | [Steam 官方商店](https://store.steampowered.com/app/1229240/Chained_Echoes/) 自述16-bit style；[獸體場景](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1229240/ss_b25ed2e671e7b616ec14e7ed3a2f483909e368c4.600x338.jpg?t=1796652333)，實測600×337。16-bit style 是美術描述，不是原機規格驗證。 |

## 將參考轉成可選的本專案樣式

先讓作者看同一角色的三個**提案**：極簡大色群、適中衣甲分區、較細的衣甲明暗。保持同一正面視角、站姿、身高與畫布，方便比較輪廓、色群與陰影的取捨。這是多項風格選擇的探索，不推論單一細緻度因素的因果；選定風格後才另比原生身高。這些是後續實驗待固定的規格，不是從商業截圖倒推出來。

選擇時看五件事：縮回實際顯示尺寸仍否認得白髮劍士；頭、胸甲、持劍手與雙靴能否分開；陰影是否成色群而非縮圖雜點；劍／盾／肩甲是否能保留清楚輪廓；願意付出多少逐格手修成本。正面先決定後，再另設四向同角色一致性與 idle 呼吸／move／attack 的逐格測試；不能把靜態好看當動畫通過。

## 圖像來源與測量界線

- 本次用官方 HTML、Nintendo 的官方 history JSON、Steam 公開 `appdetails` 回傳的 gallery URL 追到資產；**13 個選用 asset 均在記憶體解碼並實際檢視**，尺寸與原始位元組 SHA256 保存於 JSON。未下載檔案進 Git，未抽取或收集整套商業 sprite sheet。
- 圖片尺寸是 **asset 全圖** 的實測值。NES 圓框圖、Mario 展示外框、Steam 縮圖、低解析 GIF 都不是角色的原生畫布。全部 `native_character_dimensions=UNKNOWN`；URL 裡的 `600x338` 也不是量測，實讀尺寸有599×338、600×337、600×336。
- 圖中可見的明暗、色群、輪廓是視覺觀察；色盤總數、原始角色像素大小、原動畫張數、原始工程圖層均未確認。不依 JPEG 顏色採樣宣稱原作色數。
- CHRONO TRIGGER 的實看圖是現代 port；Nintendo gallery 含 VC 展示與外框，Minish Cap 是 E3 預覽。**本份未採 HD-2D 作品當傳統角色像素標準**；若後續加入，要把3D場景、光影／景深效果與2D角色分開，不能直接合成同一像素規格。
- 官方公開觀看不表示素材授權供本專案重用。本次保留頁面和 asset 連結作觀察參考，沒有把商業角色圖加入本專案角色素材、模型訓練集或日誌配圖。

本輪僅完成資料調查，**0 新產圖、0 安裝、0 key 讀取、0 遊戲下載／擷取**；尚未執行 AI 操作 pixel 工具、四向或八向動作實驗。
