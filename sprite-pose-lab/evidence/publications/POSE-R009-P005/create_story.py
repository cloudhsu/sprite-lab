"""Prepare a new bounded failure-case draft from retained R009 evidence."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

facebook='''【2D 精靈圖研究｜骨架引導整圖實驗】

拿掉隱藏線，劍為什麼還是換手？

W方向又遇到同一個問題：角色應該用遠側的右手持劍，成圖卻能從近側肩甲一路沿著袖子、護腕，追到握劍的手。我也指出，F5的刀尖跑進F4的格子。這回先把持劍側、遮擋和格界分開查。

原本的3D色塊其實有算遮擋。但Codex檢查導引程式後，發現色塊畫完，又把完整右臂和劍的骨架線疊到最上面。原本藏在身體後的部位，在參考圖上又被線條畫出來。這可能讓產圖模型收到互相矛盾的訊息，所以先做一個小對照。

A保留原導引，B只拿掉被身體遮住的線。人物外觀參照、提示詞、相機、八格動作和格位都相同，兩組都請原Luna會話重新產一張，再由原Astra逐格覆核。舊圖只留作歷史對照，沒有拿來充當這次的A。

要拿掉多少，依原3D深度決定。B共還原了1,051個線稿像素，露回同座標的色塊底。F2尤其適合檢查這件事：遠側上臂和前臂應該被遮住，但刀刃已伸到頭頂外，仍然看得見。F3高舉、F5前伸的劍線也都保留，避免把遠側整條手臂和劍一律藏掉。

結果沒有照預期修好。兩組F1和原生F8，仍由近側袖口接到握柄。F2也沒改善，B甚至多畫出一段原底稿遮住的前臂。原來把導引中的隱藏線拿掉，還不足以讓這一對AI回圖穩定理解持劍側。

B的F7有一個局部變化：近側護腕接到可辨的空手，低垂刀刃只從腿間露出。但遠側握柄和手都被遮住，不能因此說已經證明右手握劍正確。另一個問題出現在F4，A的刀尖在握柄左上，B卻轉到右上，和導引不同。

格界也繼續獨立檢查。這次兩組可辨的刀尖主體都留在F5，但F4一側還有極淡像素：A指定窗口5點，最高透明度值14；B有7點，值都是1。依原本不得越界的判準，兩組都還沒通過。我們保留原圖，沒有清掉透明邊、縮劍或移動裁切窗。

這輪是2次呼叫、2張圖集、16個原生候選格，不是16次獨立試驗。播放的第8格沿既有配方重用第1格，模型自己畫的第8格也另外保留。各組只有一張，不能把局部差異推成一般成功率，新圖與動畫也還沒有驗收。

接下來要查的是外觀參照本身。完整人物參照是SE方向，它會不會連持劍姿勢一起被帶進W？下一輪會固定這次的W導引，再比較完整人物與排除持劍姿勢資訊的身份參照。這仍是待做的假設，先把這輪的失敗和局部改善留下來，才知道下一步到底改了什麼。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''

threads=[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

拿掉隱藏線，劍為什麼還是換手？

W的3D色塊有遮擋，後來疊上的完整骨架卻又把隱藏段畫出來。這回固定相機、動作和提示詞，請AI用全線／去隱藏線各產一張。F2頭頂的劍仍要保留，不能把遠側手劍全部藏掉。''',
'''2/3 這一對AI回圖仍在F1、原生F8接到近側持劍手，B的F2還露出更多前臂。只刪隱藏線，在本例並不足夠。

B的F7近側空手較清楚，但遠手握柄被遮住，仍只能記未知；F4又多了刀角偏差。局部改善沒有讓整段通過。''',
'''3/3 共2次呼叫、2張圖集、16候選格，各組只有一張，不推一般成功率，新圖尚未驗收。

可辨刀尖在F5，F4側仍有極淡像素，零越界判準未過，原圖未清邊。下一輪才會試完整SE人物與排除持劍姿勢資訊的身份參照，看外觀圖是否連姿勢一起影響了W。 #精靈圖''']


def pair(frame,guide=False):
    return [{'path':f'evidence/experiments/R009/exports/{arm}/W/raw-cells/{frame}'+('-guide'if guide else'')+'.png',
             'box':[58 if arm=='A'else 562,345,460,450]} for arm in ['A','B']]


def labels(left='A｜完整線',right='B｜去BODY隱藏線'):
    return [{'text':left,'xy':[58,295],'size':29,'width':460},
            {'text':right,'xy':[562,295],'size':29,'width':460}]


def main():
    assert not (BASE/'story.json').exists(), 'Preserve edited story'
    facts=json.loads((APP/'evidence/experiments/R009/statistics.json').read_text(encoding='utf-8'))
    assert facts['image_calls']==2 and facts['raw_candidate_cells']==16 and facts['flagged_mode_invocations']==17
    cards=[
      {'title':'拿掉隱藏線，劍仍接到近側手','images':pair('F01'),
       'text':labels()+[{'text':'兩組F1仍能沿近側肩甲、袖口與護腕追到握柄。','xy':[58,835],'size':33},
        {'text':'這是兩次新AI回圖，不以歷史舊圖充當A。新圖尚未驗收。','xy':[58,1010],'size':29}]},
      {'title':'完整骨架，與最後可見外觀分開','images':pair('F02',True),
       'text':labels()+[{'text':'B只還原1,051個被BODY遮住的線像素，其他參照不改。','xy':[58,835],'size':32},
        {'text':'F2頭頂、F3高舉與F5前伸的劍線完整保留；導引不是成圖正確的保證。','xy':[58,1020],'size':29}]},
      {'title':'F2：頭頂刀刃可見，遠臂卻被露出','images':pair('F02'),
       'text':labels()+[{'text':'A的拳柄蓋臉髮；B又露出一段本來應被遮住的前臂。','xy':[58,835],'size':32},
        {'text':'本例遮擋沒有改善。不能為了展示完整手與劍，把遠側部件拉到近側。','xy':[58,1020],'size':29}]},
      {'title':'F7：空手更清楚，遠側握柄仍未知','images':pair('F07'),
       'text':labels()+[{'text':'B的近側手可辨為空手，低刃位於腿間；近側錯接消失有支持。','xy':[58,835],'size':32},
        {'text':'遠側手與握柄被遮住，不能把看不見的部分補成「右手已通過」。','xy':[58,1035],'size':29}]},
      {'title':'F4：B又多了刀尖角度偏差','images':pair('F04'),
       'text':labels('A｜尖端在握柄左上','B｜尖端在握柄右上')+[
        {'text':'導引要求左上，A保留這個方向，B改成右上。','xy':[58,835],'size':33},
        {'text':'持劍側、遮擋、刀角與格界各自記結果；一項較好不等於整段可用。','xy':[58,1020],'size':29}]},
      {'title':'刀尖在格內，仍要查透明邊越界','images':[
        {'path':f'evidence/experiments/R009/attempts/POSE-R009-W-ATLAS-{arm}-A01/raw.png',
         'box':[58 if arm=='A'else 562,345,460,350],'display_crop':[390,548,500,620]} for arm in ['A','B']],
       'text':labels('A｜原圖刀尖窗口放大','B｜相同窗口放大')+[
        {'text':'F04側指定窗口：A有5點非零、最高alpha14；B有7點alpha1。','xy':[58,740],'size':31},
        {'text':'可辨銀刃在F5，仍未通過原本的零越界判準；原圖未清邊或移裁窗。','xy':[58,905],'size':30},
        {'text':'2calls → 2圖集 → 16候選格；各組n=1，新圖與動畫尚未驗收。','xy':[58,1105],'size':27}]}
    ]
    sources={image['path'] for card in cards for image in card.get('images',[])}
    sources.update(['evidence/amendments/OWNER-W-OCCLUSION-20261202/feedback.json',
      'evidence/amendments/OWNER-W-OCCLUSION-20261202/grid-feedback.json',
      'evidence/experiments/R009/contract.json','evidence/experiments/R009/statistics.json',
      'evidence/experiments/R009/outcome.json','evidence/experiments/R009/checks/guide-delta.json',
      'evidence/experiments/R009/reviews/astra-results.md','evidence/experiments/R009/reviews/astra-qc.md',
      'evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build.py',
      'evidence/publications/POSE-R009-P005/build.py','evidence/publications/POSE-R009-P005/create_story.py'])
    story={'post_id':'P005','number':5,'theme':'2D 精靈圖研究｜骨架引導整圖實驗',
      'title':'拿掉隱藏線，劍為什麼還是換手？','folder':'P005_拿掉隱藏線_劍為何還是換手',
      'status':'draft','footer':'AI生成研究圖｜W單向對照｜作者尚未驗收',
      'counts':{'new_image_calls':2,'new_atlases':2,'raw_candidate_cells':16,'selected_exposures':16,
        'selected_source_cells':14,'checker_mode_invocations':64,'flagged_mode_invocations':17,
        'new_owner_accepted_cells':0,'automatic_retries':0},
      'facebook':facebook,'threads':threads,'cards':cards,
      'sources':[{'path':path,'sha256':sha(APP/path)}for path in sorted(sources)]}
    with (BASE/'story.json').open('x',encoding='utf-8')as out:
        json.dump(story,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({'post_id':'P005','sources':len(sources),'cards':6}))


if __name__=='__main__':main()
