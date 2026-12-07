"""Create one new evidence-backed draft; never rewrite an existing story or author TXT."""
from pathlib import Path
import hashlib,json,shutil

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
THEME='2D 精靈圖研究｜骨架引導整圖實驗'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def pair(title,paths,labels,body,limit):
    return {'title':title,'images':[{'path':p,'box':[58+i*504,345,460,450]}for i,p in enumerate(paths)],
      'text':[{'text':s,'xy':[58+i*504,295],'size':27,'width':460}for i,s in enumerate(labels)]+
      [{'text':body,'xy':[58,835],'size':31},{'text':limit,'xy':[58,1040],'size':28}]}

if (BASE/'story.json').exists():raise ValueError('Preserve existing story; use reviewed revision')
shutil.copyfile(BASE.parent/'POSE-MOTION-P009/build.py',BASE/'build.py')
cast=lambda d,f:f'evidence/experiments/R025/exports/cast/{d}/native-cells/F{f:02}.png'
dash=lambda d,f:f'evidence/experiments/R024/exports/dash/{d}/native-cells/F{f:02}.png'
cards=[
 pair('八方向能播，轉向還是會變大',[cast('SE',4),cast('SW',4)],['東南／同418畫布','西南／同418畫布'],
      '同一套人物與施法相位，方向切換後，視覺尺度仍有差。','完整格用同一顯示倍率，沒有依人物包圍盒偷偷調成一樣大。'),
 pair('一段能接上，還要橫看不同方向',[cast('SE',1),cast('SW',1)],['東南／起手','西南／起手'],
      '先看每向的六相位，再比較同一相位的頭身、腰帶、靴位。','這是可見影像比較，不是假裝量到角色骨長。'),
 pair('東南換列，頭和雙靴仍穩定',[cast('SE',3),cast('SE',4)],['第三格／聚勢','第四格／施放'],
      '左空手從身前抬起再伸出，右手低位持劍；原Astra逐格覆核。','原圖、固定裁窗及六曝光APNG都保留，760ms單次播放。'),
 pair('西南不能沿用東南的臉',[cast('SW',3),cast('SW',4)],['第三格／近側空臂收胸','第四格／向左前施放'],
      '本例臉胸朝左前，近側左空臂遮胸，遠側右臂仍持低劍。','未見舊SE臉或中途換手；掌指細序、握力與承重仍待驗。'),
 pair('另一種動作，還有不同的接點問題',[dash('NW',3),dash('NW',4)],['衝刺第三格','煞停第四格'],
      'NW衝刺的靴底從y400到379，21px變化保留待查。','有動作不等於定位都好了；未用逐格置中將差異藏起來。'),
 pair('回圖、動畫、驗收，各有一個分母',[cast('N',4),cast('S',4)],['背向施法','正面施法'],
      '本輪施法8次回圖、48來源格、8段760ms診斷動畫。','跨向尺度、不可見細節和主觀一倍速未認證；作者尚未驗收。')]
facebook='''【'''+THEME+'''】

八方向能播，轉向還是會變大

施法的八個方向都有連續動作了。原本以為接著只要看手有沒有拿對、臉有沒有朝對，並排一看，還有一個很直接的問題：東南切到西南，人物明顯變大。

Codex這次把每個完整418格用同一倍率放在一起，沒有依人物外框重新縮放。兩邊雖然都穿同一套衣服、做同一套六相位施法，頭、胸口和靴位所占的畫面還是不一樣。

方向各自播放時，有些地方其實有改善。原Astra看了東南與西南原圖、淺深底和動畫解碼，兩向都能讀到抬掌、聚勢、伸手施放、收回、放下。西南臉胸朝左前，近側左空臂從胸前伸出，遠側右臂保留低劍，沒有再沿用舊東南臉。東南第三格換到第四格，頭與雙靴也沒有明顯換列跳高。

但這些只支持各自的六相位，不能直接說整套轉向一致。這輪八次回圖，保存48個來源格、八段各760毫秒的診斷動畫。模型呼叫、來源格、播放曝光和作者接受，繼續分開記。

衝刺也有另一種待辦。西北向第三格到第四格，可見靴底從y400到379，上提21像素。這可能要連動作與定位一起看，不能只把人物每格重新置中，讓差異在檢視器裡消失。

所以接下來會分兩層檢查：先看每個方向內部的動作，再橫看相同相位的方向差異。3D導引留著作比較，原始回圖、固定裁窗、三底、播放時間和失敗也都留著。

這是Codex組織製作、原Luna產圖、Astra覆核的一個實際截點。施法八向能看了，跨向尺度仍待改善；掌指細序、握力、承重與一倍速主觀觀感沒有因此自動通過，作者也還沒驗收這批動畫。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''
threads=[f'1/3 【{THEME}】\n\n八方向能播，轉向還是會變大。\n\n這輪施法已保存8次回圖、48來源格、8段各760ms的診斷動畫。同一418畫布並排，東南切西南仍有明顯尺度差，沒有依外框偷偷縮成一樣大。',
 '2/3 各方向內部仍有進展：抬掌、聚勢、伸手、收回可辨。西南臉胸朝左前，近側左空臂施法，遠側右臂低位持劍；原Astra覆核未見舊東南臉或中途換手。\n\n這只支持本例可見關係，不認證逐指、握力或承重。',
 '3/3 下一步每向看完整動作，再橫看同相位的頭身、腰帶和靴位。西北衝刺還有21px靴底變化，保留待查，沒有逐格置中藏掉。\n\nCodex整理、原Luna產圖、Astra覆核；模型呼叫、來源格、曝光及作者接受分開。作者尚未驗收。 #精靈圖']
sources={'evidence/experiments/R025/outcome.json','evidence/experiments/R025/reviews/astra-eight-views-A01.md',
         'evidence/experiments/R024/outcome.json','evidence/publications/POSE-R001-P001/build.py',
         'evidence/publications/POSE-R003-P002/build_v2.py',(BASE/'build.py').relative_to(APP).as_posix(),
         Path(__file__).relative_to(APP).as_posix()}
sources.update(s['path']for c in cards for s in c['images'])
story={'post_id':'P010','number':10,'theme':THEME,'title':'八方向能播，轉向還是會變大',
 'folder':'P010_八方向能播_轉向還是會變大','status':'draft','footer':'AI研究圖／同完整格比較｜作者尚未驗收',
 'facebook':facebook,'threads':threads,'cards':cards,
 'counts':{'new_image_calls_for_cards':0,'facebook_characters':len(facebook),'threads_characters':[len(t)for t in threads]},
 'assertions':[{'path':'evidence/experiments/R025/outcome.json','keys':['actual_image_calls'],'value':8},
               {'path':'evidence/experiments/R025/outcome.json','keys':['native_sources'],'value':48},
               {'path':'evidence/experiments/R025/outcome.json','keys':['duration_each_ms'],'value':760}],
 'sources':[{'path':p,'sha256':sha(APP/p)}for p in sorted(sources)]}
(BASE/'story.json').open('x',encoding='utf-8').write(json.dumps(story,ensure_ascii=False,indent=2)+'\n')
(BASE/'EDITORIAL.md').open('x',encoding='utf-8').write('# P010 編輯依據\n\n2026-12-04｜新草稿；作者尚未驗收、未發布。\n\n新發現是八向內部相位可讀與跨向尺度仍不一致；不重複P007接招或P009計時主題。六卡均為本輪真實固定完整格，兩格並排相同倍率，不以bbox裁切抹掉尺度差。story保留來源hash與數字斷言，沒有新增模型配圖。\n\n原Astra文圖事實覆核待補；本稿不變更舊作者TXT或既有發布狀態。\n')
print(json.dumps({'post':'P010','cards':6,'new_image_calls':0}))
