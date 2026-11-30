"""Prepare P002 from three actual new calls and the original accepted anchor."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P2='evidence/experiments/R002/'
P3='evidence/experiments/R003/'
old=P2+'attempts/POSE-R002-SE-F04-A01/raw.png'
new=P3+'attempts/POSE-R003-SE-F04-A01/raw.png'
anchor=P3+'inputs/anchor-B-F05.png'
def pic(path,box,crop=None):
    row={'path':path,'box':box}
    if crop:row['display_crop']=crop
    return row
def text(t,y,size=31):return {'text':t,'xy':[58,y],'size':size,'width':960}
story={'post_id':'P002','number':2,'theme':'2D 精靈圖研究｜骨架引導整圖實驗','title':'單格可以，連在一起卻忽大忽小','folder':'P002_單格可以_連在一起卻忽大忽小','status':'draft',
 'footer':'AI 生成研究圖｜尺度跳動未解｜動畫尚未驗收',
 'counts':{'R002_new_calls':2,'R003_new_calls':1,'new_calls_total':3,'new_raw_images':3,'reused_accepted_F05':1,'automatic_retries':0,'complete_animations_at_this_stage':0,'new_images_owner_reviewed':0},
 'facebook':'''【2D 精靈圖研究｜骨架引導整圖實驗】

單格可以，連在一起卻忽大忽小

前一輪的兩張人物，美術、自然姿勢和掌指我都覺得可以，並選B作主斬基準。接下來不能只繼續看單格，要讓它真正接成完整動作，之後還有八個方向。

所以先補主斬前後兩格：F04前踏、舉臂準備往下揮，F06低位隨揮。中間的F05直接沿用原B，不重畫。這批由Codex整理導引和固定畫布，Astra預審、看相鄰動作，Luna各產一張。

F06的頭部、腰帶、弓步和兩靴大致留在F05的位置，劍往下帶，能讀成隨揮。F04卻出了新問題：舉劍和屈肘都看得懂，人物接到F05時卻像突然縮小。

頭比較高本來可能是站得較直，所以不能拿包含長劍的整張外框高度，就說人物被放大。Astra分開看頭、外套和靴子，發現F04後靴更大、落在更外側，衣服和腿也一起變厚。原導引的後踝位置沒有跟著移動，這就不能只用舉劍來解釋。

後面四格先停，保留這張失敗原圖。下一個小實驗只試一張F04：從已接受的B摘出後靴和踝部褲腳，維持原座標、原大小，放進技術導引作尺度參照。它只用在參考圖，成品仍由模型畫完整人物。

還沒產圖，Astra又攔到一個問題。透明摘錄讓底下的3D鞋尖透出來，看起來像靴頭被延長。先把摘錄合白底，再放回同一座標，確認只剩一個鞋尖後才呼叫。這次導引失敗也保留，沒有算成一次產圖失敗。

新F04的後靴確實向B的位置靠近了一些，但仍更外、仍有尺度差。這只是一張新候選對一張歷史對照，不能把改善直接歸因到參照圖，更不能說方法已成功。Astra判斷仍不足以當正式連續動作，於是結束這一格的單張重試。

這段共三次新呼叫、三張新原圖，另外沿用一張已接受F05；不是四次生成。原生裁邊、碎片和matte檢查沒有旗標，三張新圖都有殘邊旗標，仍保留明暗底預覽與原始檢查。程式結果、AI對連續性的判讀、我對新格與動畫的驗收分開記，新格和完整動畫還沒驗收。

下一輪改試整段共同上下文：把八個姿勢放在同一張圖集裡產，再按固定格窗抽出，實際連播。這會改變單格有效解析度和生成方式，只能另當一個方法試驗；圖集重畫的F05也會與原B分開展示。先看SE能不能讀成完整動作，再測背向，逐步接到八方向。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent''',
 'threads':[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

單格可以，連在一起卻忽大忽小

選B作主斬後，先補前踏舉劍F04、隨揮F06，F05原圖不動。F06大致接得上，F04雖然動作可讀，接回F05卻像人物突然縮小。單格美術可以，還有跨格尺度要處理。''',
'''2/3 不能拿含長劍的外框高度直接算人物放大。Astra分開看頭、外套、靴子，確認F04後靴更大且落在更外側。

另試把原B後靴的原座標摘錄放進技術導引。預審先抓到透明區透出3D鞋尖，合白底修正後才產圖。新後靴靠近一些，仍不足採作連續動作。''',
'''3/3 共三次新呼叫、三張新圖，另沿用一張F05；0重試。失敗圖、雙鞋尖導引、提示詞和檢查都保留。新格和完整動畫尚未驗收。

下一輪改試八姿勢同一張圖集，固定格窗抽出連播。解析度和生成方式一起變，不宣稱一般成功率。先SE，再逐步八方向；原B繼續保留。 #精靈圖'''],
 'cards':[
 {'title':'單格可以，連在一起卻忽大忽小','images':[pic(P2+'exports/body-fixed-window.png',[58,345,964,490])],
  'text':[text('F04舉劍 → 原B/F05主斬 → F06隨揮',285,27),text('動作能辨認，F04接到F05卻有尺度跳動。\n先補主斬兩側，沒有直接把後面全部產完。',910),text('三格使用同一展示裁窗；人物原圖不移動、不縮放。',1170,24)]},
 {'title':'看後靴，別只看含長劍的總高度','images':[pic(P2+'exports/rear-boot-fixed-window.png',[58,350,964,450])],
  'text':[text('固定同座標視窗，從左到右F04／F05／F06',290,26),text('舉劍前站高，頭較高可能合理。\n但後靴更大、落在更外側，衣腿也一起變厚。\n這些差異不能只用舉劍說明。',870,30),text('輪廓差異是影像證據，不是踝骨或骨長的量測。',1180,24)]},
 {'title':'技術導引也會帶進錯誤輪廓','images':[pic(P3+'guides/F04-calibrated.png',[58,355,460,440],[470,870,630,1005]),pic(P3+'guides/F04-calibrated-v2.png',[562,355,460,440],[470,870,630,1005])],
  'text':[text('左：透明摘錄透出3D趾　右：先合白底',290,28),text('Astra在生成前攔下雙鞋尖。\n修正的是技術參照，不是貼圖修補人物。\n舊導引完整保留；當時沒有產圖呼叫。',860,31)]},
 {'title':'每一步都留下為何改變方法','images':[pic(P3+'guides/F04-calibrated-v2.png',[610,340,410,690])],
  'text':[{'text':'① 先補F04／F06\n發現跨格尺度差\n\n② 原B後靴原座標參照\n預審排除雙鞋尖\n\n③ 一次新F04\n仍不足，停止單張重試','xy':[58,350],'width':510,'size':29},text('提示詞、來源hash、原圖、失敗、\n明暗檢查與AI判讀都各自保留。',1090,28)]},
 {'title':'後靴靠近了，仍沒有修好','images':[pic(old,[58,330,460,600],[400,400,1100,1100]),pic(new,[562,330,460,600],[400,400,1100,1100])],
  'text':[text('左：原F04　右：加後靴參照的新F04',285,28),text('新後靴部分向B位置靠近，仍有尺度／定位差。\n各一張，不能直接宣稱參照造成改善。',990,30),text('同一展示裁窗；兩張完整失敗候選均保留。',1170,24)]},
 {'title':'下一步要看到完整動作','images':[pic(new,[58,335,460,495],[400,400,1100,1100]),pic(anchor,[562,335,460,495],[400,400,1100,1100])],
  'text':[text('3次新呼叫／3張新圖，另沿用原B/F05。\n完整SE動畫與八方向尚未完成。',870,30),text('改試八姿勢共同圖集，固定格窗抽出連播。\n圖集的新F05與原B分開，解析度限制也記錄。',1030,29)]}
 ]}
paths={old,new,anchor,P2+'exports/body-fixed-window.png',P2+'exports/rear-boot-fixed-window.png',P2+'exports/diagnostic-windows.json',P2+'reviews/astra-adjacency-A01.md',P3+'reviews/astra-results.md',P3+'reviews/astra-preflight-A01.md',P3+'reviews/astra-preflight-A02.md',P3+'outcome.json',P3+'ASSESSMENT.md',P3+'contract.json','evidence/publications/POSE-R001-P001/build.py','evidence/amendments/OWNER-R001-20261130/binding.json'}
for c in story['cards']:
    for image in c.get('images',[]):paths.add(image['path'])
story['sources']=[{'path':p,'sha256':sha(APP/p)}for p in sorted(paths)]
dest=BASE/'story.json';assert not dest.exists();dest.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'sources':len(story['sources']),'cards':6,'counts':story['counts']}))
