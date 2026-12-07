# R007 提示詞審查草案｜F05 空左手

本輪只檢驗一件事：給定已核對的 F05 左肩至指尖姿勢，生成模型能否在指定 NW 視角保留它。生成暫停中。以下文字尚未用於生成，也未驗證結果。

## 與實際舊提示詞的差異

R006 A-F05-BODY-A01 要求畫出完整空左手，實際第三張輸入卻是持劍右手局部；當時的姿勢導引僅用手塊表示手的位置。R006 B-F05-FULL-A02 已加入 LEFT-only 裁圖、腕部中立、完整腕臂鏈和「拇指根與虎口可辨」等文字。這次不再重複加強這些形容詞。A04 裁圖所示的是另一個放鬆垂手姿勢，沒有給出 F05 的前臂軸轉；要求補出虎口還可能讓模型為了露出標誌，額外轉動手掌。

R007 改用同一具已核對的解剖左臂、同一個 F05 姿勢。目標鏡頭決定應畫出的輪廓、指節重疊與遮擋；同姿勢的側面和掌側視圖供辨認腕掌銜接、拇指根及指根次序。把輔助視角上看得清楚的特徵硬搬到 NW 輪廓，會改變手的朝向。

## 生成前先查輸入

- 目標圖有角色肩與軀幹的關係，能沿上臂、肘、前臂橈尺側、腕口和手掌追到指尖。所有輔助視圖從同一姿勢取不同相機，保留來源與相機對應。目標 NW 可見什麼、哪些手指應重疊，都先據實記下。
- 用可信人體模型或相近肩肘位置的真人參照，核對這個姿勢所需的前臂旋轉與腕姿。另一個視角能揭示模型原本畫了什麼；同一模型的多張圖不能獨力證明它符合人體運動。先完成這項檢查才有可供提示詞引用的姿勢。
- 凍結此格的輸入版本、圖號與職責。目標圖決定姿勢；兩張輔助圖只解釋同一姿勢的解剖；去除手部的材質圖只提供配色與護臂外觀。若目標仍是方塊、臂掌來源姿勢不同、或參照彼此衝突，退回修導引，繼續暫停生成。

## 可嵌入 v3 的英文段落

> Render the empty anatomical left arm for frame F05 exactly as posed in Image 1, the NW target view. Follow the shoulder, elbow bend, forearm rotation, wrist and finger bases as one connected arm. Images 2 and 3 show that very same pose from other cameras. Use them to identify the thumb base, index-to-little-finger order and which surface of the hand faces the NW camera. Draw only the contours and finger overlaps visible from Image 1. Keep the wrist rotation and finger curl shown there, including any naturally hidden thumb web. Apply the gray bracer and character materials from Image 4. Preserve Image 1’s framing and scale.

圖號要和實際附件一一對上。輸出範圍、遮罩與最終合成規格沿用實驗工作單。這段刻意未指定拇指在畫面左或右，也未為露出虎口而指定新的腕角。

## 產後要能否證什麼

先以原生手部局部說明可見掌面／手背、拇指根、食指至小指的次序及彎向；寫下若作另一側解讀，哪個可見特徵會矛盾。再看整臂，對照 F05 參照檢查肘彎平面、前臂如何旋到腕口、掌向和灰護臂是否連得上。兩次觀察要有各自的證據，並揭露審查者曾見過哪些預期資訊。可以另以反側手形作審查者的已知反例，永遠不要把反例交給生成模型當參照。

若輸出把指根順序反過來、旋腕改變掌向、或為顯露虎口破壞遮擋，即可指出具體失敗。當目標本就遮住虎口，照實遮住是正確的可見性；若剩餘證據仍不足以核實本輪關鍵手別，保留 UNKNOWN 並阻擋候選，再找更好的檢查證據。提示詞對齊了參照分工，但不能保證模型忠實跟隨，也不能證明人體可達、左右手正確或獨立盲審已通過。

## 實際v3逐字審查

已讀實際的 F05-BODY-left-hand-v3.txt、INPUT_READINESS.md、PROMPT_CHANGES.md 與 WORKFLOW.md。前面英文草案的「Images 2 and 3 … from other cameras」不適用正式附件。實際 Image 1 是 NW 目標全圖；Image 2 是從 Image 1 同相機、同姿勢裁出的放大手臂，裁圖倍率不改變成品手部大小；只有 Image 3 提供同一模型、同一姿勢的掌側／側面觀察。Image 4 限於材質與配色。

實際 v3 已要求依橈尺側、掌背及指根順序判讀，沒有指定拇指在畫面左右，也明文禁止為看清楚而轉掌、張開拇指或移肘。仍建議將「Preserve the side where the thumb ROOT originates,the thumb-index web,and the ordered index-to-little-finger knuckle fan from the actual target.」整句換為：

> Match the thumb base, thumb–index web and index-to-little-finger knuckle order wherever they are visible in Image 1, and retain Image 1’s existing overlaps wherever they are hidden.

如此即使虎口只在 Image 3 看得見，模型也有清楚的目標可遵循。另需收緊輸入表 Image 3 的「或」：與目標相近的真人／其他模型可作呼叫前的可達性補證；實際送入模型的 Image 3 必須與提示詞一致，使用 Image 1 同一具左臂模型、同一姿勢的其他相機視圖。這次核對限於語義與前置條件；Image 1–3 尚未就緒，維持生成暫停。
