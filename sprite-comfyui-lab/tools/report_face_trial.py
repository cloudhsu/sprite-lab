"""Write final factual R004 workflow and limits from saved result receipts."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parents[1]/'research/experiments/R004'
def main():
    s=json.loads((BASE/'summary.json').read_bytes());a,b=s['groups']
    results=f'''# R004｜整圖與頭頸裁圖修臉

文件ID COMFY-R004-RESULTS｜2026-12-17｜程式配方 {s['program_result']}｜兩張新圖：作者尚未驗收。

原 R003 A01 因臉歪被退回的判斷保持有效，本輪不是重新接受原圖。已接受的 Pixel B 沒有修改，也沒有提供作參照。

## 實際執行與分母

| 項目 | 實測 |
| --- | --- |
| Luna內建工具請求 | 3：A01輸入失敗1＋A03回圖1＋B03回圖1 |
| 額外的產圖前reader失敗 | A02一輪：原角色唯讀沙箱阻擋收據寫入，影像工具0次；B02未派送 |
| 原生回圖 | 2；原生尺寸 A {a['native_dimensions']}、B {b['native_dimensions']}，原檔未改 |
| 最終合成 | 2，512×512；內容追蹤／對位救援0次 |
| Comfy graphs | 10＝舊校正4＋RGB校正4＋最終2；本機模型0次 |
| API／外部key | 0次；沒有讀key或探測額度 |
| 自動重試 | 0；失敗批次停止，A04／A05各有明確預審與具名恢復工單 |
| 作者已檢視新圖 | 0/2；接受0、退回0，尚無美術接受率 |

成功回圖的工具等待 A {a['image_tool_elapsed_ms']/1000:.3f} 秒、B {b['image_tool_elapsed_ms']/1000:.3f} 秒。這是工具呼叫起迄，不是可觀測的底層模型推論。失敗A01沒有包裝器完整計時結果；functions顯示2.3秒腳本wall，不能當成推論秒數。實際Comfy伺服器／提交到讀回時間在各graph/result.json。未做本輪worker RAM量測。

## 校正發現

原樣貼回A／B都與原圖完全相同，仍不足以證明遮罩正確。舊診斷色兩組各有2,431點與預期差1階，遮罩外0差，故 checks/calibration.json 保留 FAIL，未在此時開Luna額度。

`probe_mask_reader.py` 用同一 pinned `VideoFromFile` 解碼器觀測：L8遮罩白像素讀成0.9961089491844177，RGB編碼白像素精確1。黑像素兩者都0；全圖／裁窗的三個RGB通道逐點等於原L8的2490個可編輯像素。Astra離線乘加與儲存截斷精確重現舊診斷色。

只改遮罩編碼，保留幾何、提示詞及門檻。新四項校正各自逐像素通過。新版COLOR A／B直接比對及兩者對原expected均0差，另保存 direct-comparison 收據；不以程式中引用舊L8圖的冗餘欄位冒充新圖證據。這個發現限定本輪ComfyUI0.49.0解碼路徑，不泛化到所有版本。

## 請求與合成的分別

A輸入原圖512²，B輸入原生128²頭頸裁片，提示詞逐字相同。兩組都從原始模型方形畫布以固定LANCZOS映回A512²／B128²；沒有依新頭部位置調整、追蹤、縮放部件或置中。B在全圖貼回座標(184,8)，A(0,0)，白取來源，resize_source=false。

| 程式觀測 | A | B |
| --- | --- | --- |
| 最終符合固定配方 | {a['final_composite_exact_recipe']} | {b['final_composite_exact_recipe']} |
| 最終遮罩外變更／分母 | {a['final_outside_mask_changed_pixels']}/{a['outside_mask_pixel_denominator']} | {b['final_outside_mask_changed_pixels']}/{b['outside_mask_pixel_denominator']} |
| 最終遮罩內變更／分母 | {a['inside_mask_changed_pixels']}/{a['inside_mask_pixel_denominator']} | {b['inside_mask_changed_pixels']}/{b['inside_mask_pixel_denominator']} |
| 映射回圖的觀測域內、遮罩外RGB變更 | {a['mapped_model_outside_mask_changed_pixels']}/{a['mapped_model_observed_outside_mask_denominator']} | {b['mapped_model_outside_mask_changed_pixels']}/{b['mapped_model_observed_outside_mask_denominator']} |

A的模型觀測域是全512²；B只有128²裁窗，窗外UNKNOWN。上述RGB變更是逐像素差，不等於語意缺陷。最終遮罩外零差是合成保護，不能證明模型的局部精準度。

## 尚不足與下一步

每組一張，固定A先B後；同原Luna會話，沒有獨立隨機化或盲測。輸入上下文及臉部生成取樣密度一起變，因此只比較這一對實際流程。底層影像模型／種子UNKNOWN。讀圖、修臉、合成通過都不等於人物或像素工藝被接受。

需看眼鼻口下巴是否在同一頭部朝向下自然，並查髮線、耳側、下顎及頸部交界的硬邊／重影。手與道具原缺陷保留。不能以鏡射、挪臉、變形或逐格縮放來補算本輪成功。先取得作者對兩張臉及接縫的回饋，再決定是否試mask範圍或羽化；不擴方向／動畫。

原始檔、固定映射、mask、最終圖、實際呼叫與失敗、Astra各輪預審都在本目錄。重現需重新具名審核呼叫；一次性工單不可直接重開。校正及最終兩張皆保存UI／API JSON、實際request bytes/hash、prompt_id/history/artifact。沒有安裝額外節點或更改ComfyUI上游原始碼。
'''
    workflow='''# R004 實際流程續記 A03

本文件追加在原WORKFLOW.md之後；預審與失敗檔案保持原樣。以summary.json及各receipt為數量依據。新版預審以preflight-v5.json、兩個A03/B03工單為準。

1. 固定第一張退回圖A01並複製位元；鎖來源SHA、完整512²、半開裁窗(184,8,312,136)、頭頸128²。改善：避免換來源挑圖；不足：來源本身非可用整個人物。
2. 人工先定2490像素二值臉部遮罩，保留L8原檔／覆蓋預覽／RGB衍生。改善：兩路貼回同範圍；不足：硬邊與遮罩外頭型可能限制修正。
3. 固定相同prompt、各1次、原Luna、opaque；存完整tool packet及script。Comfy只准LoadImage/ImageToMask/ImageCompositeMasked/SaveImage。改善：生成與合成分開；不足：底層模型與seed不可得。
4. 原Astra預審A01阻擋lease可重開、非精確loader及驗完又讀檔問題；保留原版，v2修正並加標準lease回歸測試。改善：執行可追溯；不足：inline仍靠人工轉錄。
5. 保存Comfy0.49.0、clean commit81ede5430d11d1b4020e8bf0d84fbf990896696e、frontend1.61.21、Python3.14.6／Torch2.16CPU與719node schema／依賴lock。硬體探針編碼錯誤記UNKNOWN，不當成RAM量測。
6. 執行四個舊校正graphs，各一次。IDENTITY兩個PASS、COLOR兩個FAIL；原樣貼回無法測出遮罩白值不足。改善：失敗在產圖前攔截；停止Luna開放。
7. 以pinned decoder離線觀測L8白0.996108949／RGB白1，保留probe與原Astra重算證據。改善：找到數值路徑原因；不足：只在本版本與當輪檔案觀測。
8. 新A03預審只改PNG遮罩編碼；四新graphs都比原expected精確通過，另讀新版COLOR A/B存hash／0差。改善：不靠容差繞過錯誤。
9. 開原A01具名額度；Luna手抄inline漏一段路徑，工具1次請求、0回圖，B01未派送。立即停止並逐位元還原hold。failure和實際錯誤script保留，沒有重跑原A01。
10. A04另立A02/B02、累計工具cap3。Astra核對短loader、同一hash驗過bytes的source-reader、一次性export、精確collector。改善：工具路徑不再由模型手抄；成本：一次可避免的工具失敗，持續列入分母。
11. A02 reader通過驗證但寫source-export時被原Luna唯讀沙箱拒絕，影像工具0次；B02取消，還原hold。A05把收據寫入留root，reader全唯讀，不升權／換角色。root另排他登記派送ticket；可重讀的receipt不冒稱原子消耗門檻。
12. root依序claim A03→ticket→原Luna只檢視本組ref→同cell載入執行→等待完整turn→所有reader與host事件稽核→核對exactouter／reader命令與source bytes／host prompt-ref SHA-alpha／savedPath與output_hint→原位元raw。A成功收存後才派B；B不檢視A新回圖。保留同角色既有上下文，不能宣稱獨立盲測。完成後還原原hold，保存close-A05 hash。原圖保留原生尺寸／mode／alpha，未縮放或修alpha。
13. 只依事前整張畫布映射產生A512²、B128²衍生，驗mask內opaque。保存映射配方、raw SHA與衍生SHA；沒有依臉位置自動移動。
14. 各提交一次既有comfy-v3/COMPOSITE-A/B：同RGBmask、固定xy、resize_source=false，從乾淨原圖貼回。保存runtime來源與最終artifact位元／request／history／時間。
15. summarize_face_trial.py獨立按mask索引算期望，核對兩final固定配方、遮罩外0差。原生raw／mapped／final分開保存；RGB差不當人物正確率。
16. 同一viewer增加R004/R003選單；可看同128²頭窗、完整final、native、mapped與mask。窄畫面使用A/B標籤；作者尚未驗收，R003退回維持。
17. U002一份人讀TXT（FB／三段Threads／IG）＋六PNG同層；來源、製作與審查在research/publications，不搬到根evidence。新篇三平台草稿；文章未替作者驗收。

每一步的剩餘限制由RESULTS.md和實際Astra成果覆核補足。root完成網頁／機械驗證後提交推送並讀回遠端；提交狀態不等於品質接受。
'''
    for name,text in [('RESULTS.md',results),('WORKFLOW-A03.md',workflow)]:
        with (BASE/name).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print('Wrote append-only R004 results and workflow')
if __name__=='__main__':main()
