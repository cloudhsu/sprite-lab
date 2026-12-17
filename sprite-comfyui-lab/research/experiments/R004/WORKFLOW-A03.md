# R004 實際流程續記 A03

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
