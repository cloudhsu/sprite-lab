"""R010 negative reference comparison plus one R011 visible-state repair case."""
from pathlib import Path
import json
import hashlib
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

facebook='''【2D 精靈圖研究｜骨架引導整圖實驗】

F1／F8：近側手這次空出來了

我追問「F1/F8換手處理好了?」時，答案還沒有。前一輪只是確認：拿掉被身體遮住的骨架線，仍不足以讓W方向的第一格站姿、第八格回站，穩定用對持劍側。

接著Codex和Astra先查人物參照。完整參照本身是SE方向，會不會連持劍姿勢一起帶進W？這次用相同W導引和相同提示詞，各產一張新圖：A用完整人物，B只保留原圖同座標的頭部像素，其餘透明。沒有重畫頭，也沒有鏡像角色。

兩張仍然拿錯。F1和模型自己畫的F8，都能從近側銀肩甲沿袖子、護腕，追到握柄。頭部版還把外套改成金扣窄身款，銀刃、簡單灰護手變成紅刃和金色圓飾。這次不是只移除武器，也一起減少了服裝、姿勢和比例資訊，所以不能單獨歸因某一樣東西。

下一步回到完整人物參照，保留同一W骨架導引，只做一次更明確的文字修復。提示詞直接描述這個相機下能看到的關係：近側銀肩甲下的左袖連到空手；遠側右手的握柄依身體遮擋留在後面，只畫從人物輪廓外露出的低位刀段。第七格保留自己的回收姿勢，沒有強套站姿。

還補清楚一個容易混淆的要求：「完整武器留在自己的格子」是在限制空間範圍，不是要求整把劍都必須露出來。否則為了展示劍和握柄，又可能把遠側的手移到近側。

這次的新候選，F1的近側袖口終於接到空手，低刃另從腿間露出。Astra也另外看了模型原生F8，在淺、深、青三種底色下都支持同樣判讀。這不是靠播放時複製F1，假裝第八格已經修好；原生兩格確實分開檢視。

不過遠側的實際握持仍被身體遮住，手掌細節和握柄連線留作未知。這裡能說的是「原先可見的近手接柄錯誤消失」，沒有把看不見的部位想成已經通過。

其他項目繼續分開記。F2臉前沒有橫過的持劍前臂，F3高舉、F4刀尖轉左上、F5前伸、F6下收可辨；但F3到F4的靴底影像位置上移約21像素，連播自然度還要看。刀尖主體在格內，另一格仍有兩點極淡alpha1，第九格也有14點，原圖都保留，沒有逐格置中或清邊湊通過。

這段研究合計三次呼叫：兩張身份參照對照，加一張文字修復候選，共24個相關原生格。最後這張只有一次生成，和歷史前版比較，不是新的A/B，也不能把改善全歸因文字或推成一般成功率。

新W候選已放在同一網頁，能切原生F1、原生F8、底稿和連播。可見換手問題在這一版有了改善，整段動畫還沒有完成美術驗收。其他方向也不能直接套用「近側就是左手」，仍要回到各自相機與動作相位判斷。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''

threads=[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

F1／F8：近側手這次空出來了

先用完整人物／只留頭部，讓AI各產一張W圖集。兩張仍接到近側持劍手，頭部版還改了衣服與劍。只剩身份頭像，在這一對並沒解決換手。''',
'''2/3 再回完整人物參照，做一次文字修復候選：明寫W近側左袖連空手，遠側握柄按身體遮擋；劍留在格內，不代表整把劍要露出。

這張AI回圖的原生F1、F8，近手接柄錯誤都消失了，低刃與空手分開。遠側握持被遮，仍記未知。''',
'''3/3 兩次參照對照＋一次修復，共3次呼叫、24個相關原生格。修復只有一張，對照歷史前版，不是新A/B，不推一般成功率，新圖尚未驗收。

播放F8另重用F1；原生F8保留檢查。21像素足底位置變化和極淡殘邊仍記錄，其他方向也得各自判相機與遮擋。 #精靈圖''']


def pair(a,b):
    return [{'path':path,'box':[58 if i==0 else 562,345,460,450]}for i,path in enumerate([a,b])]


def label(a,b):
    return [{'text':a,'xy':[58,295],'size':28,'width':460},{'text':b,'xy':[562,295],'size':28,'width':460}]


def main():
    assert not (BASE/'story.json').exists()
    old='evidence/experiments/R010/exports/A/W/raw-cells/'
    new='evidence/experiments/R011/exports/W/raw-cells/'
    cards=[
      {'title':'F1／F8：近側手這次空出來了','images':pair(old+'F01.png',new+'F01.png'),
       'text':label('R010 A｜歷史前版','R011｜單次修復候選')+[
        {'text':'原Astra支持：新候選F1近袖連空手，低刃在腿間，與近手分離。','xy':[58,835],'size':32},
        {'text':'遠側實際握持仍未知；這是本候選的可見修正，作者尚未驗收。','xy':[58,1030],'size':29}]},
      {'title':'完整人物／只留頭部，先比參照','images':[
        {'path':'evidence/experiments/R010/inputs/A-full-identity.png','box':[58,345,460,450],'display_crop':[500,500,1040,1050]},
        {'path':'evidence/experiments/R010/inputs/B-head-identity.png','box':[562,345,460,450],'display_crop':[500,500,1040,1050]}],
       'footer':'生成參照｜原B像素遮罩｜非本輪模型回圖',
       'text':label('A｜完整SE人物參照','B｜同座標只保留頭部')+[
        {'text':'兩組模型收到的都是1254²畫布；此卡用相同窗口放大顯示。','xy':[58,835],'size':30},
        {'text':'頭部8998個非零像素保留原RGBA；衣服、姿勢、比例資訊一併減少，不是只刪武器。','xy':[58,1010],'size':29}]},
      {'title':'只給頭部，換手仍在，造型也變了','images':pair(old+'F01.png','evidence/experiments/R010/exports/B/W/raw-cells/F01.png'),
       'text':label('R010 A｜完整人物','R010 B｜頭部參照')+[
        {'text':'兩張F1仍由近側護腕接握柄；B另變成金扣外套、紅刃與金色護手。','xy':[58,835],'size':31},
        {'text':'這一對不支持頭部參照能修換手，服裝資訊減少的代價也需記錄。','xy':[58,1040],'size':28}]},
      {'title':'原生第八格，也要另外檢查','images':pair(old+'F08.png',new+'F08.png'),
       'text':label('R010 A｜原生F08','R011｜原生F08')+[
        {'text':'新原生F8同樣近側空手、低刃分離；兩個原生觀察來自一次圖集呼叫。','xy':[58,835],'size':31},
        {'text':'播放另按配方重用F1，不把那次複製算成第二次生成或自然回站通過。','xy':[58,1040],'size':28}]},
      {'title':'F2與F7：各自檢查遮擋相位','images':pair(new+'F02.png',new+'F07.png'),
       'text':label('R011 F02｜抬肘','R011 F07｜回收')+[
        {'text':'F2刃由頭後上露，臉前無橫過前臂；F7近側空手，低刃在腿間。','xy':[58,835],'size':31},
        {'text':'隱藏握柄維持未知；回收格不套站姿的位置，其他方向也需重判相機。','xy':[58,1030],'size':28}]},
      {'title':'動作與透明邊，還要接著檢查','images':pair(new+'F03.png',new+'F04.png'),
       'text':label('R011 F03｜高舉','R011 F04｜啟斬')+[
        {'text':'最低實色影像由y400到y379，上移21px；不是踝骨或承重真值，仍要看連播。','xy':[58,835],'size':30},
        {'text':'刀尖窗口2點alpha1、第9格14點都保留；沒有逐格置中或清圖湊通過。','xy':[58,1030],'size':28}]}
    ]
    sources={im['path']for c in cards for im in c.get('images',[])}
    sources.update(['evidence/experiments/R010/contract.json','evidence/experiments/R010/outcome.json',
      'evidence/experiments/R010/statistics.json','evidence/experiments/R010/checks/reference-delta.json',
      'evidence/experiments/R010/reviews/astra-results.md','evidence/experiments/R010/reviews/astra-qc.md',
      'evidence/experiments/R011/contract.json','evidence/experiments/R011/outcome.json',
      'evidence/experiments/R011/statistics.json','evidence/experiments/R011/reviews/astra-results.md',
      'evidence/experiments/R011/attempts/POSE-R011-W-ATLAS-A-A01/prompt.txt',
      'evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build_v2.py',
      'evidence/publications/POSE-R011-P006/build.py','evidence/publications/POSE-R011-P006/create_story.py'])
    story={'post_id':'P006','number':6,'theme':'2D 精靈圖研究｜骨架引導整圖實驗',
      'title':'F1／F8：近側手這次空出來了','folder':'P006_近側手空出來了_遠側握持仍未知',
      'status':'draft','footer':'AI生成研究圖｜W可見修正候選｜作者尚未驗收',
      'counts':{'new_image_calls':3,'identity_comparison_calls':2,'single_repair_calls':1,'new_atlases':3,
        'raw_candidate_cells':24,'selected_exposures':24,'selected_source_cells':21,
        'sprite_checker_invocations':96,'sprite_flagged_invocations':24,'reference_checker_invocations':4,
        'custody_parser_errors':1,'additional_image_calls_for_custody_recovery':0,
        'automatic_retries':0,'new_owner_accepted_cells':0},
      'facebook':facebook,'threads':threads,'cards':cards,
      'sources':[{'path':p,'sha256':sha(APP/p)}for p in sorted(sources)]}
    with (BASE/'story.json').open('x',encoding='utf-8')as out:json.dump(story,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({'post':'P006','sources':len(sources),'cards':6,'new_image_calls_for_cards':0}))


if __name__=='__main__':main()
