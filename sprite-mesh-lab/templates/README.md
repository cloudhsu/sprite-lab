# templates

目前沒有另外的範本。新方向可複製既有的 `research/experiments/R002/rigs/<方向>.json` 再改：

- `source`、`source_sha256`：來源圖，相對於專案根目錄。
- `order`：由後到前的零件順序。
- `joints`：關節位置。`S/E/W/G/TIP` 是持劍手的肩、肘、腕、握點、劍尖；`HIP`、`NECK` 是骨盆和脖子；`legF`、`legB`、`farm` 是前腿、後腿和另一隻手。
- `layers`：每個零件的 `poly` 輪廓、`minus` 要扣掉的上層零件、`fill` 補畫步驟（`row`／`col` 沿橫向或直向延伸顏色、`line` 補線、`cap` 圓端、`poly` 補色塊、`clear` 擦除）。

座標一律是放大四倍之後的像素。動作寫在同輪的 `motion.json`，角度是螢幕角度：0向右、90向下。
