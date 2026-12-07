"""Two-sheet run experiment: real improvements and unresolved joins, not a pass."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
THEME='2D 精靈圖研究｜骨架引導整圖實驗'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def frame(r,n):return f'evidence/experiments/{r}/exports/move/E/frames/F{n:02}.png'
def pair(title,a,b,la,lb,text,limit):
    return {'title':title,'images':[{'path':p,'box':[58+i*504,345,460,450]}for i,p in enumerate([a,b])],
      'text':[{'text':t,'xy':[58+i*504,295],'size':27,'width':460}for i,t in enumerate([la,lb])]+
      [{'text':text,'xy':[58,835],'size':31},{'text':limit,'xy':[58,1040],'size':28}]}
if(BASE/'story.json').exists():raise ValueError('Preserve existing story')
shutil.copyfile(BASE.parent/'POSE-MOTION-P011/build.py',BASE/'build.py')
cards=[
 pair('每張能切，不代表接得起來',frame('R037',4),frame('R037',5),'原兩張法／第四格','原兩張法／第五格',
      '八格拆成兩張，各畫四格，靴子和劍終於完整；換到第五格，人物卻變大。',
      '真實東向跑步試驗，同一418畫布；保留缺陷，作者尚未驗收。'),
 pair('先確認留下了完整人物',frame('R037',3),frame('R037',4),'前半／提膝','前半／跨步',
      '舊八欄版固定映射會裁掉實色靴部；改四欄後，兩張的實色裁失與欄邊均為0。',
      'alpha至少128算此處實色。較低alpha損失與邊緣警示仍保留，0不等於動畫合格。'),
 pair('回到第一格，也會突然縮回',frame('R037',8),frame('R037',1),'原兩張法／第八格','沿用前半／第一格',
      '同一畫布髮頂由約35回到60，落差25像素。頭肩與身體也一起變小。',
      '沒有把後半張另縮小，也沒有逐格重新置中；這版只供失敗診斷。'),
 pair('把前半實圖，交給後半作參照',frame('R039',4),frame('R039',5),'新上下文／沿用第四格','新上下文／新第五格',
      '以第一格完整人物替換重複參照，再明示第五格換腳。4→5髮頂落差由26降到12像素。',
      '劍維持前下斜，頭肩仍略大。上下文與一句相位文字一起改，只試一次，不作純因果。'),
 pair('另一個接點，也要獨立確認',frame('R039',8),frame('R039',1),'新上下文／第八格','原樣沿用／第一格',
      '8→1髮頂落差由25降到11像素，劍斜向較一致；回圈時仍看得出人物縮小。',
      '髮頂是影像位置代理，不能拿這組數字當人體比例改善率或一般成功率。'),
 pair('像在跑，還要確認有沒有換腳',frame('R039',1),frame('R039',5),'第一格／前半原圖','第五格／後半新圖',
      '兩格提膝與空手前擺仍太相似。褲腿互相遮住，無法可靠確認已換成對側腳承重。',
      '新試驗只多1次回圖，沿用前半4格；8曝光、680ms診斷循環，尚未選用或驗收。')]
facebook=f'''【{THEME}】

每張能切，不代表接得起來

跑步動畫這輪先處理東向。前一版把八格排成一長列，靴子會跨進隔壁欄，照預定座標映射又會裁掉實色部分。Codex改成兩張、每張四格，原Luna各產一次，先把完整人物保住。

這一步有改善。兩張的實際尺寸相同，八格也共用一個事先定好的映射，實色裁失和欄邊實色都為0。映射時被裁掉的低 alpha 像素與邊緣警示都有記錄，沒有為了讓檢查過關而逐格移動人物。

但Astra把八格接起來看，另一個問題出現了：第四格接第五格，頭肩和身體一起變大；第八格接回第一格，人物又縮回去。前半和後半各自有跑步姿態，放在同一圈仍接不起來。

接著只重做後半。前四格原樣保留，把第一格的完整人物交給後半當尺寸與畫法參照，另補一句第五格要換腳。這次同時改了參照上下文和相位文字，只有一次新呼叫，不能拿來證明是哪一項單獨有效。

新結果的兩個接點都有改善：在同一個418畫布上，髮頂落差分別由26、25像素降到12、11像素，劍也維持較一致的前下斜角。不過頭肩仍略大，回圈還看得到縮小。髮頂只是影像位置的代理，這些數字不是人體比例改善率。

還有一件不能略過：第一格和第五格都像是同一側提膝，空手也同樣前擺。褲腿互相遮住，Astra無法可靠確認第五格已換成對側腳承重。八格都有跑步動勢，不代表完整左右換腳已經做到。

所以這兩版都留在同一檢視頁作對照，暫不替換目前選用的移動版本。新試驗是沿用前半四格、後半新增一次回圖，再組成八曝光、680毫秒循環；不是八次生成，也不是八格都驗收了。

這輪留下的方法是：切格完整、跨張尺度、步態交替，要各自檢查。下一輪得同時保住全段尺度與相位，不能靠把半張圖縮小來掩蓋問題。原圖、失敗、提示詞、參照、映射與覆核都有留存，作者尚未驗收這批動作。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''
threads=[f'1/3 【{THEME}】\n\n每張能切，不代表接得起來\n\nCodex把跑步八格改成兩張、原Luna每張產四格，完整靴刃保住了。Astra接起來卻發現4→5人物變大、8→1又縮回。這批仍待作者驗收。',
 '2/3 保留前半，只新產一次後半：用第一格實際人物作比例參照，另明示第五格換腳。兩接點髮頂落差由26、25降到12、11像素，劍姿也較一致；後半仍略大。\n\n參照與一句文字一起改、只試一次，不能推單項因果或一般成功率。',
 '3/3 第一格與第五格提膝仍太相似；褲腿重疊，無法可靠確認對側腳承重。切格完整、尺度接續、步態交替要分開檢查。\n\n沿用4格＋新回圖1次，組成8曝光／680ms循環；保留失敗對照，尚未選用或驗收。 #精靈圖']
sources={'evidence/experiments/R031/outcome.json','evidence/experiments/R037/outcome.json','evidence/experiments/R039/outcome.json',
 'evidence/experiments/R037/reviews/join-astra-A01.md','evidence/experiments/R039/reviews/join-astra-A01.md',
 'evidence/experiments/R039/inputs/context-delta.json','evidence/experiments/R039/exports/move/E/receipt.json',
 'evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build_v2.py',
 (BASE/'build.py').relative_to(APP).as_posix(),Path(__file__).relative_to(APP).as_posix()}
sources.update(im['path']for card in cards for im in card['images'])
story={'post_id':'P012','number':12,'theme':THEME,'title':'每張能切，不代表接得起來','folder':'P012_每張能切_不代表接得起來','status':'draft',
 'footer':'真實AI回圖／完整固定格對照｜作者尚未驗收','facebook':facebook,'threads':threads,'cards':cards,
 'counts':{'facebook_characters':len(facebook),'threads_characters':[len(t)for t in threads],'new_image_calls_for_cards':0},
 'assertions':[{'path':'evidence/experiments/R037/outcome.json','keys':['actual_model_image_calls'],'value':2},
 {'path':'evidence/experiments/R039/outcome.json','keys':['actual_model_image_calls'],'value':1},
 {'path':'evidence/experiments/R039/outcome.json','keys':['duration_ms'],'value':680},
 {'path':'evidence/experiments/R039/outcome.json','keys':['solid_mapping_loss'],'value':0},
 {'path':'evidence/experiments/R039/outcome.json','keys':['selected_for_production'],'value':False}],
 'sources':[{'path':p,'sha256':sha(APP/p)}for p in sorted(sources)]}
(BASE/'story.json').open('x',encoding='utf-8').write(json.dumps(story,ensure_ascii=False,indent=2)+'\n')
(BASE/'EDITORIAL.md').open('x',encoding='utf-8').write('# P012 寫作交接\n\n2026-12-07｜公開FB＋Threads草稿，作者尚未驗收、未發布。\n\n面向AI角色動畫開發者：四欄兩圖修了裁切，卻引入跨張尺度跳；借實圖改善但未通過，腿部相位仍未知。沿P010/P011敘事與固定hashtags，不冒充作者情緒或接受。\n\nCodex整理來源／製圖，原Luna原圖，原Astra原結果與文圖覆核。採完整418格同尺寸比較，不bbox裁人物；六卡全是真實實驗衍生排版，新增影像生成0次。source hashes與assertions在story；前半共享、n=1和compoundchange明列。原作者稿不改，唯一重建入口build.py。\n')
print(json.dumps({'post':'P012','cards':6,'sources':len(sources),'card_image_calls':0}))
