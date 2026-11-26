# R009實際工作流程

文件ID：DOC-R009-WORKFLOW｜版本：1｜日期：2026-11-19｜狀態：兩次試驗完成，投影FAIL保留

規則來源：生成前[round-v1](contracts/round-v1.json)、[tile座標](contracts/boot-tile-layout-v1.json)；閱讀版：[單格完整情境](../../../SINGLE_FRAME_WALKTHROUGH.md)。本紀錄依實際檔案整理，不把後見的原因推測冒充生成前已知。

```mermaid
flowchart LR
  s1["1｜記錄原話與固定動作"]
  s2["2｜重播查方靴像素來源"]
  s3["3｜固定雙靴局部座標"]
  s4["4｜A01自然皮靴產圖"]
  s5["5｜原圖及合成複核"]
  s6["6｜A02位置點有界修正"]
  s7["7｜新透明畫布輸出"]
  s8["8｜保留FAIL與後續缺口"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
  s5 --> s6
  s6 --> s7
  s7 --> s8
```

| 步驟 | 實際操作／輸入 | 留存輸出／結果 |
| --- | --- | --- |
| 1 | 拆開使用者「方靴」觀察、「3D露底」原因假設，以及對主斬動作正評 | [原話](reviews/OWNER-FB049-FB050.md)；凍結雙靴區外不變，不將動作正評擴成全圖驗收 |
| 2 | 從透明畫布只貼R008正式三層；另從原始AI BODY重算同一全層變換 | [guide-free-replay](checks/guide-free-replay.json)整張0差異；雙靴可見RGBA也是AI BODY來源；推測模型模仿方塊，未證明其內部機制 |
| 3 | 固定兩個180×180原生局部圖，各放大至627×627排成1254工作圖；固定採用ROI與反向映射 | [tile契約](contracts/boot-tile-layout-v1.json)與[目標圖](inputs/boot-edit-target.png)；補丁下緣用替換透明清除舊角，不只alpha疊加 |
| 4 | root寫prompt，同一Luna執行A01；原方靴作編輯目標，既有自然靴作材質參考 | [A01](attempts/R009-NW-F05-BOOT-STYLE-A01/raw.png)；真實回圖成功，方角改善，但鞋底投影變平 |
| 5 | root／Astra檢原始工作圖與V001實際成品；查脛部、鞋底代理點、接縫與區外像素 | [Astra A01](reviews/ASTRA-boots-A01.md)；脛接點大致保留，後脛接縫約3px階差，不能作投影合格 |
| 6 | 保留A01材質，改用沒有靴外形的位置點圖；固定鞋底三點與脛中線，第二次亦是最後一次呼叫 | [新輸入圖](inputs/sole-and-shin-position-guide.png)與[A02契約](contracts/orientation-retry-v2.json)；初版未送出的導引曾修正脛取樣位置，舊稿另存history/input-drafts；A02未恢復原投影 |
| 7 | 同一publisher按revision產生V001／V002；完整舊靴ROI清除，保存正式五層裁圖／mask，鎖定非零座標，新建透明畫布輸出 | [V002配方](composites/R009-V002/NW-F05.json)、[像素讀取](checks/R009-V002/clean-export-read-log.json)；只讀5正式層，guide0，重播差異0，靴區外差異0 |
| 8 | 跑既有4種sprite QC、真正3D注入拒絕反例、3項標準unittest、實圖深淺底與viewer檢查；分開列結果 | [統計](STATISTICS.md)與[評估](ASSESSMENT.md)；兩次回圖不等於兩次美術成功。關閉本輪生成許可，64格仍是後續工作 |

來源檢查曾把alpha=0下不可見RGB差異也算成靴來源不符，後來改為可見／半透明像素比較：左12、右3個完全透明像素的隱藏RGB差異另報，雙靴可見像素差異0。整張正式圖層重播仍是嚴格完整RGBA比較，差異0；沒有放寬合成驗證以掩蓋3D露底。

專案新增的[export_locked_frame.py](../../../tools/export_locked_frame.py)只補「正式圖層來源角色、hash與鎖定座標」的具體缺口，繼續使用Pillow合成與既有Skill QC；沒有改Skill、沒有將3D方塊程序渲染冒充AI人物。
