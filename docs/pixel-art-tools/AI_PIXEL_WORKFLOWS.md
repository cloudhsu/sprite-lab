# AI 製作像素美術：可對照的工作流程

文件 ID：`SPRITE-AI-PIXEL-WORKFLOWS-001`｜版本：1.0｜查證：2026-12-15（Asia/Taipei）
狀態：官方能力調查＋實驗設計建議；作者尚未驗收。這份調查沒有執行產圖或工具繪圖，不把建議當成 R004 結果。來源索引：[ai-pixel-workflow-sources.json](ai-pixel-workflow-sources.json)。

**值得先比較的是「同一套流程，換一般2D參照或pixel art參照」，再分開看轉換與重畫各自改善了什麼。** 原生像素模型、LLM操作繪圖API、姿勢動畫則是後續可比較的另外幾條路徑；不能把不同工具的結果差異都歸因於參照圖。

本文件依現行 [Lab 治理](../../LAB_GOVERNANCE.md)：pixel 主線為 AI 操作像素工具直接畫角色，先選同角色正面風格，再四向動作，穩定後八向；純轉換是可保留的對照。這裡整理可實作的類型，**沒有做業界使用頻率統計**。

## 先分清四個名詞

| 名詞 | 本專案要觀察的事 | 不能直接推出的結論 |
|---|---|---|
| 像素風格圖 | 畫面看起來有階梯、方塊或復古色彩 | 大張圖的方塊不一定對齊同一邏輯網格；加 pixel art 提示詞不保證適合 sprite。 |
| 指定像素網格 | 宣告原生畫布和邏輯像素大小，輸出及放大過程符合這個網格 | 每張 raster 圖都有像素；只數像素／顏色不能判斷它是好 pixel art。 |
| 純轉換 | 縮小、色盤映射、量化、網格重建，主要處理既有像素 | 不代表重新設計過輪廓、手掌、衣甲色群或姿勢。 |
| 重畫／修繪 | 在目標畫布上重新安排輪廓、色群和細節，可由模型重生或 LLM 操作繪圖 API | 不保證保留原人物或解剖正確；應保存轉換底稿和修繪差異，另作驗收。 |

例如 Ludo 官方把 Free Pixel 描述為只有 pixel look、沒有 strict grid；其他具名像素樣式及 Ignis Pixel 才另有網格說明。不能把同一服務所有樣式當成相同保證。[Ludo 官方像素流程：Styles／FAQ](https://ludo.ai/docs/sprite-generator/pixel-art-sprites)

## 六條流程及其邊界

| ID／流程 | 步驟 | 官方能力依據與可用性限制 | 本輪實測狀態 |
|---|---|---|---|
| **W01 一般2D → 純像素化** | 原圖與alpha → 固定構圖／目標畫布 → 縮小／色盤映射 → 原生尺寸與整數放大檢視 | Pillow `resize`、`quantize` 可做這些轉換；需固定 resample、palette、dither 和透明處理。它不是AI模型，不會理解角色部件。[Pillow Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html) | 本調查未執行；適合作基線。 |
| **W02 一般2D → 像素化底稿 → AI修繪** | W01底稿 → 固定角色／像素風格要求 → 局部重畫輪廓、臉、手、衣甲 → 再檢查 | PixelLab 有 image-to-pixel-art 的 guidance／palette；RD 有 image edit／inpainting。**模型式轉換與單純量化是不同操作**；mask範圍、大小及模型入口各有限制。[PixelLab](https://www.pixellab.ai/docs/tools/image-to-pixel-art)、[RD Edit Tools](https://retrodiffusion.ai/app/guide/api) | 官方有能力；本專案此比較的實際改善量待對照。 |
| **W03 pixel art參照 → 同一套轉換／修繪** | 先存未處理參照 → 與W01/W02相同畫布、色盤、工具、修繪預算 → 檢查保留與破壞 | 可上傳既有pixel起始圖；Ludo建議用自然尺寸、乾淨網格，放大匯出不會新增細節。[Ludo：既有pixel與True Size](https://ludo.ai/docs/sprite-generator/pixel-art-sprites) | 是參照類型的對照組，並非新的工具已證明更好。 |
| **W04 原生像素生成模型** | 固定角色說明／參照 → 專用pixel模型／style與目標尺寸 → 保留raw → 網格、角色及美術檢查 | RD官方宣稱提供真實網格及1×下載；API依style限制尺寸和參照欄位。這是供應商能力宣稱，仍要驗回圖；API需有效帳號／key／額度。[RD首頁](https://retrodiffusion.ai/)、[API](https://retrodiffusion.ai/app/guide/api) | 本調查0呼叫；不將服務標語當本專案通過。 |
| **W05 LLM直接操作像素繪圖API** | LLM讀參照 → 產生／修訂繪圖指令與色群 → Pyxel原生畫布作圖 → 檢視 → 有界修改 | Pyxel有 `Image.pset`、line／rect／fill等繪圖操作和PNG保存；**Pyxel是繪圖／遊戲工具，不是產圖模型**。LLM看圖及編排像素的品質需另外驗證。[Pyxel API Reference](https://raw.githubusercontent.com/kitao/pyxel/main/docs/api-reference.md) | 符合pixel主線；本調查沒有執行或評斷其他輪次。 |
| **W06 姿勢／動畫控制** | 凍結選定造型 → 參照／骨架／關鍵幀 → 產生動作 → 原生格、地面錨點、連播和銜接檢查 | PixelLab可編骨架、凍結幀與inpaint；骨架功能至少Tier 1。Ludo有Ignis Pixel／關鍵幀／motion工作流，特定motion來源有限制；RD的rotate只產八個朝向，**不是八向各自完整動作**。[PixelLab骨架](https://www.pixellab.ai/docs/tools/animate-with-skeleton)、[Ludo](https://ludo.ai/docs/sprite-generator/pixel-art-sprites)、[RD動畫](https://retrodiffusion.ai/app/guide/api) | 靜態風格確認後再擴；骨架正確不算人物或動畫已通過。 |

```mermaid
flowchart LR
  A[一般2D參照] --> C[固定轉換流程]
  B[pixel art參照] --> C
  C --> D[轉換底稿：先獨立檢查]
  D --> E[相同預算的AI修繪或API重畫]
  E --> F[最終圖：再檢查]
  B --> G[不處理的pixel參照基線]
  H[原生pixel模型或LLM從空畫布畫] --> F
  F --> I[作者選定正面風格]
  I --> J[四向動作／連播；穩定後八向]
```

上圖是**本專案建議的對照設計**，不是任何供應商已驗證的完整流程。

## 先做的小規模對照

1. **固定同一角色與一個正面站姿。** 用可比較的一般2D與pixel參照；記各自hash、視角、輪廓、遮擋與既有缺陷。若人物、構圖或比例同時不同，就不能把差異只歸為「2D／pixel參照」。
2. **保存兩個未處理輸入，其中pixel原圖是B0基線。** 不強迫本來乾淨的pixel圖先縮小；若為控制流程仍讓它通過相同轉換，另保留B0，才能辨識是哪一步破壞它。
3. **第一段只比較轉換。** A1＝一般2D過固定轉換，B1＝pixel參照過同一流程；保留畫布、位置、濾鏡、palette、dither、alpha與輸出尺寸。工具自動調尺寸／palette也必須記錄。
4. **第二段再比較修繪。** A2、B2各從自己的底稿，以相同角色要求、可改區域、輪數／時間預算修繪；原圖和每次指令都留。若另換繪圖API或生成模型，應拆下一輪，不能和參照因素混在一起。
5. **分段判讀。** 先看A1/B1，才看A2/B2及B0；分開回答「轉換省了多少工」「修繪改善什麼」「新增什麼錯」。樣本少只作探索，不據一張圖宣稱成功率較高。

對W05，修繪應留下可重現的繪圖指令／程式或顯式像素修改；**只將縮圖匯入Pyxel再顯示，不等於LLM已重畫**。Pyxel `Image.load(include_colors=False)` 會轉到目前palette，`True`則可能替換palette；這個匯入行為要算在轉換步驟。官方接受部分繪圖座標為float，若本輪要求整數座標，這是實驗自行加的約束，不能稱工具本來只收整數。[Pyxel Image／Graphics API](https://raw.githubusercontent.com/kitao/pyxel/main/docs/api-reference.md)

## 每段需要留下什麼

| 階段 | 必留產物 | 有改善時才能說什麼 | 仍不足時怎麼記 |
|---|---|---|---|
| 輸入 | 原圖、hash、alpha、畫布與角色框、參照用途 | 只說起點和待解問題 | 遮住／看不清的手掌或細節記UNKNOWN，不代猜。 |
| 轉換 | 輸出底稿、完整參數、色盤、軟體版本、位置與尺寸 | 網格／尺寸／色盤更符合規格 | 五官、持物輪廓變糊或縮沒，是轉換損失；不算AI重畫失敗。 |
| 修繪 | 各輪指令／prompt、mask或部件範圍、程式、前後圖、模型可取得資料 | 明確指出輪廓／色群／比例等哪一項改善 | 換手、錯掌、裝備消失、改角色、出現多餘輪廓分項列，不用網格通過抵銷。 |
| 輸出 | 原生PNG、另存的整數倍預覽、palette與alpha檢查 | 技術規格通過與美術接受分欄 | AI覆核與作者尚未驗收分開；未測的動作不標完成。 |
| 動畫 | 逐格、非等速時間表、地面線／錨點、連播、接續結果 | 說哪個方向／動作／格已檢查 | 八朝向圖不能當八向動畫；單格合理不能當連播穩定。 |

建議記錄轉換耗時、AI呼叫／修繪輪數、實際工具操作及人工修補時間，和各段缺陷數；不能把三次改同一張圖算成三個獨立成功樣本。色群是否乾淨、是否認得同一角色、動作是否可讀需要視覺判讀；機械檢查只能輔助。

## 官方文件已知限制

- **Pillow轉換沒有語意補畫。** `quantize` 可指定色盤及dither；RGBA的預設量化方法和RGB不同，不能省略alpha流程。為跨格一致性採共用palette是我們的實驗選擇，不是單次 `quantize` 自動保證。[Image.quantize／resize](https://pillow.readthedocs.io/en/stable/reference/Image.html)
- **PixelLab尺寸不能直接當原生細節。** 官方說image-to-pixel-art一般縮小4倍，超過建議尺寸可能再resize；同頁tier大小描述還重複寫Tier 1，具體方案上限保留待確認，不替官方修正成另一方案。沒有在這次查證API與此UI功能完全相同。[Image to pixel art](https://www.pixellab.ai/docs/tools/image-to-pixel-art)
- **RD依style查欄位。** `reference_images` 是內容／風格引導；`input_image`／edit／pixelate是另一條入口。文件概述的Core img2img例子和default style欄位表對 `input_image` 有不一致，應以當次可用style及驗證結果確認，不能假設所有style通用。局部inpaint的mask規則也和其他工具不同。[API：Images In／Styles／Edit Tools](https://retrodiffusion.ai/app/guide/api)
- **Ludo的像素匯出不是補細節。** Pixel Art匯出採nearest-neighbor，True Size保尺寸／對齊；Ignis Pixel建議乾淨網格輸入。Edit Spritesheet會重渲整段，應由原動畫再改，避免沿上一版累積漂移；有像素樣式也不代表有精確palette生成控制。[官方指南](https://ludo.ai/docs/sprite-generator/pixel-art-sprites)
- **骨架導引仍要修人物。** PixelLab官方流程本身包含估骨架後手修、凍結好幀及inpaint；這支持逐段檢查，不支持「骨架正確就確保手掌與比例正確」。[骨架建議流程](https://www.pixellab.ai/docs/tools/animate-with-skeleton)

價格和免費資格沿用 [FREE_TRIALS.md](FREE_TRIALS.md)，本次不重新擴張價格調查。Pyxel／Pillow API文件可公開讀取，不代表本機安裝版本已匹配；雲端功能需要相應帳號、工具與額度，本調查都未使用。

這輪只新增上述文件與來源JSON：**0安裝、0金鑰讀取、0產圖／繪圖呼叫、0測試執行、0commit**。R004及其他Lab的實作、實測與作者回饋仍以各自research紀錄為準；本文件不回寫或代替它們。
