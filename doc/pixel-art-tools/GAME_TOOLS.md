# 實際製作 Pixel art 遊戲的工具

2026-12-15｜依使用者後續問題補充；官方文件調查，尚未在本專案安裝或整合新工具。

## 先按工作選工具

| 工作 | 工具 | 適合處理什麼 | 官方來源 |
|---|---|---|---|
| 畫角色、逐格動畫 | Aseprite | 圖層、cels、洋蔥皮、動畫標籤、sprite sheet PNG/JSON、命令列匯出；官網有購買版與試用版 | [功能](https://aseprite.org/) |
| 開源像素編輯器 | Pixelorama | 多圖層／逐格、洋蔥皮、sprite sheet/GIF、tilemap layers、批次匯出 | [官方介紹](https://pixelorama.org/) |
| 編輯關卡地圖 | Tiled | 正交／等角／六角地圖、物件層、地形規則、自動配置和多格式匯出；免費開源 | [官方介紹](https://www.mapeditor.org/) |
| 用 Python 寫像素遊戲 | Pyxel | 復古遊戲引擎，官方基本規格16色、4聲道；免費、MIT | [官方介紹](https://kitao.dev/pyxel/) |
| 製作完整2D遊戲 | Godot | 專用2D渲染／物理、TileMap、sprite／cutout動畫、粒子與shader；主要使用GDScript或C# | [2D文件](https://docs.godotengine.org/en/stable/tutorials/2d/introduction_to_2d.html)、[程式語言與功能](https://godotengine.org/features/) |
| 用 AI 產角色／動畫素材 | PixelLab、Retro Diffusion | 雲端生成服務；Python SDK或HTTP/API、模型/style與方案條件另查。官方產圖功能不替人體或八向驗收 | [本調查主表](README.md) |

**使用者提到的未具名 Python 工具仍有兩種合理讀法。** 如果是「用Python製作pixel art遊戲」，Pyxel吻合；如果是「用Python呼叫AI生成pixel art」，PixelLab官方SDK吻合。名稱尚未確認，文件不代替使用者選定。

Godot的GDScript受Python等語言啟發，但它是獨立語言；官方功能頁將Python列在社群提供的語言綁定，不能因此稱Godot為官方Python遊戲引擎。[官方說明](https://godotengine.org/features/)

## 和 Sprite Lab 怎麼接

1. **畫圖／修圖**：在Aseprite或Pixelorama檢查像素輪廓、色盤、逐格時長及圖層。保留既有raw，再另存修訂。
2. **地圖**：用Tiled製作地圖時，先確認遊戲引擎可讀的格式或匯入工具；用Godot也可考慮其內建TileMap流程。
3. **遊戲執行**：Pyxel適合Python復古規格的遊戲試片；Godot適合需要較完整2D場景、物理及角色動畫的遊戲。
4. **AI素材**：PixelLab／Retro Diffusion先做存取與輸出契約小試驗，再驗角色、掌向、武器、透明度與方向。這次只有文件收集，沒有替新服務開付費呼叫。

目前Sprite Lab的GPT參照試驗是1024插畫式人物；若要研究原生64/128像素角色，必須先定色盤、邏輯角色高度、畫布、pivot及匯出格式。直接縮小插畫與原生像素生成是兩條方法，實驗時分開記錄。Pyxel的16色規格也需另做美術規格選擇。

這份清單只按官方功能說明用途。新工具是否符合本專案匯出／播放要求，仍待實測；既有研究、日誌、模型測試及官方條款分別沿原資料權威保存。
