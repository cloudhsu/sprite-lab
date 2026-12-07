"""Initial eight-direction atlas findings, including failed candidates, no art calls."""
from pathlib import Path
import hashlib
import json
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
CASES={'N':'R005','NE':'R006','E':'R006','SE':'R004','S':'R006','SW':'R006','W':'R006','NW':'R006'}
def cell(d,f):return f'evidence/experiments/{CASES[d]}/exports/{d}/raw-cells/{f}.png'
def pic(path,box,crop=None):
    x={'path':path,'box':box}
    if crop:x['display_crop']=crop
    return x
def text(t,y,size=30):return {'text':t,'xy':[58,y],'size':size,'width':960}
font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',27)
montage=Image.new('RGB',(1008,580),'#e6ece5');draw=ImageDraw.Draw(montage)
for i,d in enumerate(CASES):
    x=i%4*252;y=i//4*290;draw.text((x+12,y+7),d+' / F05'+(' 跨格'if d=='W'else''),font=font,fill='#24473f')
    im=Image.open(APP/cell(d,'F05')).convert('RGBA').resize((252,252),Image.Resampling.LANCZOS);montage.paste(im,(x,y+38),im)
montage.save(BASE/'eight-direction-F05.png')
wraw=APP/'evidence/experiments/R006/attempts/POSE-R006-W-ATLAS-A01/raw.png'
window=(360,520,540,650);src=Image.open(wraw).convert('RGBA').crop(window);detail=Image.new('RGBA',src.size,'#e6ece5');detail.alpha_composite(src);detail=detail.resize((720,520),Image.Resampling.NEAREST)
draw=ImageDraw.Draw(detail);draw.line([(232,0),(232,520)],fill='#d87921',width=4);draw.text((15,15),'F04',font=font,fill='#24473f');draw.text((255,15),'F05',font=font,fill='#24473f');detail.convert('RGB').save(BASE/'W-grid-boundary-detail.png')
(BASE/'diagram-recipe.json').write_text(json.dumps({'montage':'Eight full native cells, all same252/418 presentation scale; no sprite export transformed','boundary':{'source':str(wraw),'source_sha256':sha(wraw),'window':list(window),'uniform_presentation_scale':4,'overlay':'orange line at originalx418 cell boundary'},'new_art_calls':0},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
stats=json.loads((APP/'evidence/deliveries/POSE-ANIMATION-20261130/initial-eight-summary.json').read_text(encoding='utf-8'))
assert stats['counts']['model_image_calls']==8 and stats['counts']['candidate_raw_cells']==64 and stats['counts']['selected_unique_source_hashes']==56
story={'post_id':'P003','number':3,'theme':'2D 精靈圖研究｜骨架引導整圖實驗','title':'八方向連播後，揪出跨格與轉臉','folder':'P003_八方向連播後_揪出跨格與轉臉','status':'draft','counts':stats['counts'],'footer':'AI 生成研究圖｜V001診斷｜新圖與動畫尚未驗收',
 'facebook':'''【2D 精靈圖研究｜骨架引導整圖實驗】

八方向連播後，揪出跨格與轉臉

這次先把atk01做成八方向、每向八次曝光，放到同一份網頁，能選方向、逐格看，也能連續播放。這篇記錄的是最初V001診斷版，包含失敗，還不是八向都正確的遊戲素材。

前一輪逐張生成時，舉劍格接回主斬會忽然縮小。這回改成每個方向一次產一張3×3圖集，把整段姿勢放進共同上下文。Codex準備來源與程式，Astra逐批預審、看原圖和切片，Luna沿原會話產圖。

這批八次呼叫得到八張1254×1254原圖，固定切出64個418×418原生候選格。播放有八向各八次曝光，但F08明定重用F01，所以選用的是56種來源格。原生第八格仍保存，可以切換來看。64格不是64次獨立生成，也不能當成64次成功。

至少現在能一起看出起劍、過頭、前踏、主斬、隨揮和回收。Astra看有序靜格，認為SE、NE的相鄰動作比前幾輪逐張回圖連續；但有效單格解析度、共同上下文和生成方式一起變了，只能說這次結果，不能直接歸因哪一項有效。

不同視角也讓檢查變得具體。S正面的主斬，護手下只露一小段寬刃；E側面的刀看起來長得多。這和導引的透視縮短相符，不能看到正面的劍短，就把它補成側向長刃。

但N的第六格出現另一種問題：導引裡，前臂和刀身應受軀幹遮擋，回圖卻讓握手和一段銀刃往右伸，變成側掃。SW則是劍與跨步朝左，臉卻一直偏右。我看了也補了一句：「SW的臉是往SE方向。」這是方向層的缺陷確認，沒有把其他格或整段都當成驗收。

W的問題更直接。第五格刀尖跨進第四格，固定切開後，第四格右邊多一枚銀片，第五格卻變成斷刃。程式也對應抓到碎片和邊界旗標。不能挪動裁窗或擦掉銀片，就說整段修好了，原始圖集必須留著查。

回站也沒有自動解決。NW原生第八格比第一格高約26px；播放重用第一格後，第七格接到第八格仍有約28px的垂直跳動。重用第一格是播放配方，不代表模型自然回到了同一個地面位置。

中途還出過一次程式錯誤：NE原圖正確，切圖入口卻取了E原圖，九個裁窗全用錯來源。Astra對照原圖逐像素攔下，後一批先停。我們保留錯版，不重新產圖，改成具名工作、來源hash、每格像素與播放來源一起核對，測試也補上兩個不同來源的案例。

八向瀏覽器連播已驗過各相位與745ms單次停格，那是軟體行為檢查。64個原生格都有殘邊程式旗標，仍保留明暗與青底覆核；掌指細部、靴別或實際承重看不清的地方也不硬算通過。新圖集的F05是重新畫的候選，原B還在，接受狀態不轉移。

接下來先處理我指出的SW面向，試一張明確左前視角的頭部參照，再看能否帶動整段完整人物生成。W跨格、N遮擋、NW收尾和E視角漂移也各自留下後續項目。這一輪的價值，是把整段、視角和切圖流程的問題一起攤出來，逐步留證據修正。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent''',
 'threads':[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

八方向連播後，揪出跨格與轉臉

atk01初版八向都能逐格看、連播了。每向一次3×3圖集，八次呼叫抽64個原生候選格；播放F08重用F01，共56種選用來源。這是含失敗的診斷版，不把64格當64次成功。''',
'''2/3 S正面短露刃符合透視，不能補成側向長劍。但N隨揮把應遮住的刀畫成側掃，SW向左出劍卻朝SE轉臉；W刀尖更跨到前一格，切出銀片和斷刃。

NW也不是重用第一格就接好了：F07接播放F08仍跳約28px。原圖、原生第八格和播放選格分開保留。''',
'''3/3 NE還曾切錯成E，Astra逐像素攔下。修正來源入口、保留錯版，不重產原圖，新增不同來源的回歸測試。

瀏覽器已驗八向745ms一次停格；這是軟體檢查。殘邊旗標、未知掌指與實際動作接受仍分列。下一步先修SW臉朝SE，再處理W跨格等問題。原B和新F05不混為一談。 #精靈圖'''],
 'cards':[
 {'title':'八方向連播後，問題一起看見','images':[pic('evidence/publications/POSE-R006-P003/eight-direction-F05.png',[58,330,964,640])],
  'text':[text('同相位F05：八方向的原生候選格',280,27),text('8次圖集呼叫／64原生格／8段診斷動畫。\nW含跨格缺陷，其他已知問題也不隱藏。',1020,30),text('同一完整格窗、相同展示比例；未移動人物修正。',1190,23)]},
 {'title':'同一次上下文，看完八個相位','images':[pic('evidence/experiments/R004/attempts/POSE-R004-SE-ATLAS-A01/raw.png',[58,315,964,780])],
  'text':[text('SE原始圖集：八姿勢＋第九空格',270,26),text('原生第8格保留；播放F08另重用F01。\n每格418²，較獨立1254²回圖的有效解析度低。',1130,27)]},
 {'title':'正面露刃短，不一定是劍畫短','images':[pic(cell('S','F05'),[58,330,460,630]),pic(cell('E','F05'),[562,330,460,630])],
  'text':[text('左：S正面　右：E側向',280,28),text('S的刀朝鏡頭，只露小段寬刃；E側向較長。\n投影縮短與被身體遮擋，要和真實長度分開看。',1010,29)]},
 {'title':'第五格的刀尖，跑進第四格','images':[pic('evidence/publications/POSE-R006-P003/W-grid-boundary-detail.png',[58,345,964,630])],
  'text':[text('W原始圖集局部，橘線為固定x418格界',285,26),text('刀刃跨線：F04多銀片，F05切成斷刃。\n保留原圖與失敗切片，不挪裁窗掩蓋。',1030,30),text('同一原圖視窗4倍展示；橘線是技術標註。',1190,23)]},
 {'title':'身體和劍向左，臉卻往SE','images':[pic(cell('SW','F05'),[58,330,460,620]),pic('evidence/experiments/R006/exports/SW/raw-cells/F05-guide.png',[562,330,460,620])],
  'text':[text('左：SW回圖　右：當時同相位導引',280,27),text('作者確認：「SW的臉是往SE方向」。\n原版不採用；新的方向參照另輪試驗，未貼頭修補。',1010,29)]},
 {'title':'重用第一格，也還有過渡跳動','images':[pic(cell('NW','F07'),[58,330,460,590]),pic('evidence/experiments/R006/exports/NW/frames/F08.png',[562,330,460,590])],
  'text':[text('NW：左F07　右播放F08（重用F01）',280,27),text('最下實像素y363 → y391，約28px位差。\n重用是配方，不是自然回站已經通過。',970,30),text('原生第8格另存；新圖集與整段動作尚未驗收。',1160,25)]}
 ]}
paths={'evidence/deliveries/POSE-ANIMATION-20261130/initial-eight-summary.json','evidence/deliveries/POSE-ANIMATION-20261130/INITIAL_STATISTICS.md','evidence/deliveries/POSE-ANIMATION-20261130/checks/ATLAS-A04/receipt.json','evidence/amendments/ATLAS-REVIEW-20261130/assessments.json','evidence/amendments/OWNER-SW-FACING-20261130/feedback.json','evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build.py','evidence/publications/POSE-R006-P003/build.py','evidence/publications/POSE-R006-P003/diagram-recipe.json','evidence/experiments/R006/reviews/astra-batch-01.md','evidence/experiments/R006/reviews/astra-batch-02.md','evidence/experiments/R006/reviews/astra-batch-03.md'}
for d in CASES:paths.add(cell(d,'F05'))
paths.add('evidence/experiments/R006/attempts/POSE-R006-W-ATLAS-A01/raw.png')
for c in story['cards']:
    for image in c.get('images',[]):paths.add(image['path'])
story['sources']=[{'path':p,'sha256':sha(APP/p)}for p in sorted(paths)]
p=BASE/'story.json';assert not p.exists();p.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'post_id':'P003','sources':len(paths),'cards':6,'model_calls_for_cards':0}))
