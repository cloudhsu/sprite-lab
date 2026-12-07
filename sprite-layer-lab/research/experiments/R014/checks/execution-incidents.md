# R014執行／工具問題記錄

維護：root｜日期：2026-11-20｜範圍：本輪流程問題，與美術缺陷分開

- 初始兩個sandbox讀取因Windows CreateProcessAsUserW error5未啟動，改用已授權workspace的受檢執行；沒有圖片呼叫。
- preview_body.py初次缺少previews目錄而FileNotFoundError；建立目錄後重跑，原始PNG未改，非產圖失敗。
- 第一版只讀style-registration probe誤把前腳當後腳，髮ROI也混灰甲/刃。未套任何修正，原錯報告保留；改用既有connected-components擇髮塊及分開後鞋ROI，v2另存。
- RIGHT-HAND-DETAIL-A01唯一一次呼叫被image tool以input moderation/violence拒絕，request ID 04235324-8140-4761-a9a3-bc569019173f。執行代理exit0不代表有圖；raw不存在，response/stderr明載，沒有重送。序列佇列正確停止，LEFT獨立繼續原已審job。
- Browser A01 phase-ID regex在嵌套JS字串掉反斜線，測不到transition。修成[0-9]後A02實測17次轉換；不是把A01改PASS。
- A02暴露舊setTimeout相對排程會疊加DOM/繪圖成本，循環約820ms。保存舊app.js後改monotonic deadline，A03兩循環750.3/747.5ms；圖片hash未變。
- pivot exact比較在V006為false：新camera與舊F05尾數差3.92e-10px。V007採保留F05值作canonical，純metadata，不動任何像素。原報告不覆寫。
- V005較小肩口mask、V006肩口修好但F01有12px游離分量，V007依BODY自身輪廓清掉；各版與差異都保留。最後仍有小台階及真正部件殘紫，不標零瑕疵。
