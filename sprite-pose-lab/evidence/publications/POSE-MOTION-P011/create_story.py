"""New R038-backed draft, same series renderer and author protection."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
THEME='2D 精靈圖研究｜骨架引導整圖實驗'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pair(title,a,b,la,lb,text,limit):
    return {'title':title,'images':[{'path':p,'box':[58+i*504,345,460,450]}for i,p in enumerate([a,b])],
        'text':[{'text':t,'xy':[58+i*504,295],'size':27,'width':460}for i,t in enumerate([la,lb])]+
        [{'text':text,'xy':[58,835],'size':31},{'text':limit,'xy':[58,1040],'size':28}]}
def frame(round_id,direction,index):return f'evidence/experiments/{round_id}/exports/hurt/{direction}/native-cells/F{index:02}.png'
if (BASE/'story.json').exists():raise ValueError('Preserve existing story')
shutil.copyfile(BASE.parent/'POSE-MOTION-P010/build.py',BASE/'build.py')
cards=[
 pair('受擊八向補齊，回縮怎麼回站？',frame('R038','E',2),frame('R038','E',4),'東向／最大回縮','東向／回站',
      '不只換一個站姿：頭肩後退、雙膝縮低，再回彈與收勢。','原Luna完整人物回圖，Codex切格，Astra覆核；作者尚未驗收。'),
 pair('開始後仰，與縮到最深分開看',frame('R038','E',1),frame('R038','E',2),'第一格／開始反應','第二格／回縮最深',
      '同一側護臂一路連到低位劍柄，另一手張開，四相位保持朝右。','可見連接有支持，掌指細序與真正握力仍不能從這張圖確定。'),
 pair('髮頂上升，要連靴位一起判讀',frame('R038','E',3),frame('R038','E',4),'第三格／前傾回彈','第四格／站直收勢',
      '第三格到第四格換列，髮頂升高、靴底仍在相近高度。','和回站相容；不直接當作漂移，也沒有逐格平移來消掉姿勢變化。'),
 pair('正面與背面，也要讀到回縮',frame('R026','S',2),frame('R026','N',2),'正面／縮低','背面／縮低',
      '同一受擊主題沿八個視角檢查，不用一張翻圖冒充另一方向。','這裡沿用原七向來源，本輪沒有重新生成它們；作者尚未驗收。'),
 pair('斜角的空手與劍，要分清前後',frame('R026','SW',2),frame('R026','NW',2),'西南／近側空臂','西北／背斜回縮',
      '近側空手張開、遠側低劍保留；遮住的握柄不強行搬到前面。','Astra逐格判可見關係；重疊處的指掌與承重仍待驗。'),
 {'title':'沒回圖，先確認有沒有到產圖那一步','images':[{'path':frame('R038','E',2),'box':[58,345,460,450]}],
  'text':[{'text':'先前東向工作','xy':[562,345],'size':31,'width':460},{'text':'前置工具失敗\n影像呼叫0次\n原始回圖0張','xy':[562,410],'size':36,'width':460},
          {'text':'這次另建工作\n1次影像呼叫\n4來源／400ms一次','xy':[562,610],'size':32,'width':460},
          {'text':'原提示詞與三張參照的內容保留，只有路徑改到新工作。','xy':[58,850],'size':31},
          {'text':'舊失敗不刪；八向合計8次回圖、32來源，不把四格算四次生成。','xy':[58,1050],'size':28}],
  'footer':'真實工作紀錄與AI回圖｜本輪新增1張｜作者尚未驗收'}]
facebook=f'''【{THEME}】

受擊八向補齊，回縮怎麼回站？

受擊動作最後補的是東向。這次要看的不是人物有沒有站好，而是開始後仰、縮到最低、往前回彈，再站直收勢，四個相位能不能接起來。

東向原本有一筆沒出圖的工作。Codex查了實際事件，工具在載入產圖封包前就中止，影像模型根本沒有被呼叫。這和模型畫出錯誤手腳是兩種問題，不能一起記成一次產圖失敗。

舊工作和失敗紀錄留下來，另外建立具名工作，沿用原本的提示詞與三張參照圖。為了讓輸出和檢查仍在各自的目錄內，參照檔複製到新位置；Astra逐項核對，內容與順序都相同，實際送出的封包則記自己的新雜湊。原Luna只呼叫一次，回來一張四相位完整人物圖。

這次最深的回縮落在第二格：頭肩往後、雙膝彎下。第三格身體前傾回彈，第四格才站直。第三格到第四格剛好跨圖集的列，髮頂升高，但靴底仍在相近高度。不能只看頭的位置就說它跳了，也沒有把每格重新置中，讓動作變化消失。

Astra看過原圖、淺深青三種底色與動畫解碼。四格朝右，同側護臂到劍柄的連接可追，另一手張開，沒有觀察到換手。掌指細序、握力和真正承重，仍有看不清楚的地方。

加上先前七個方向，受擊已有八向可檢視的診斷動畫。每向四個來源格，依序停55、95、110、140毫秒，合計400毫秒，播放一次後停在回站。這輪只新增東向一張，不是重新產八張。

原圖、切格、動畫、警示和前置失敗都留著。同一網頁可以切方向逐格比較，接著還要看一倍速的回站是否自然；作者尚未驗收這批動作。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''
threads=[f'1/3 【{THEME}】\n\n受擊八向補齊，回縮怎麼回站？\n\nCodex整理來源與切格、原Luna新增東向一張、Astra覆核。開始後仰、雙膝縮低、前傾回彈、站直收勢，四相位先分清；這批仍待作者驗收。',
 '2/3 最深回縮在第二格。第三到第四格跨列時髮頂升高，靴底仍相近，和回站相容；不能只看頭的位置就判定漂移，也沒有逐格置中。\n\nAstra支持可見朝向與護臂到劍柄的連接，掌指細序、握力與承重仍有未知。',
 '3/3 東向先前沒回圖，是工具在產圖前就停止，實際影像呼叫0次。保留舊紀錄後，原提示詞與三張參照內容移到新工作，再由原Luna呼叫一次。\n\n加上原七向，每向4來源、400ms一次，共8向診斷；不是把四格算四次生成。一倍速自然度仍待驗。 #精靈圖']
sources={'evidence/experiments/R038/outcome.json','evidence/experiments/R038/reviews/astra-result-A01.md',
 'evidence/experiments/R038/inputs/equivalence.json','evidence/experiments/R026/outcome.json',
 'evidence/experiments/R026/reviews/astra-seven-views-A01.md',
 'evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build_v2.py',
 (BASE/'build.py').relative_to(APP).as_posix(),Path(__file__).relative_to(APP).as_posix()}
sources.update(im['path']for card in cards for im in card['images'])
story={'post_id':'P011','number':11,'theme':THEME,'title':'受擊八向補齊，回縮怎麼回站？','folder':'P011_受擊八向補齊_回縮怎麼回站',
 'status':'draft','footer':'AI研究圖／完整固定格比較｜作者尚未驗收','facebook':facebook,'threads':threads,'cards':cards,
 'counts':{'facebook_characters':len(facebook),'threads_characters':[len(t)for t in threads],'new_image_calls_for_cards':0},
 'assertions':[{'path':'evidence/experiments/R038/outcome.json','keys':['actual_image_calls'],'value':1},
               {'path':'evidence/experiments/R038/outcome.json','keys':['duration_ms'],'value':400},
               {'path':'evidence/experiments/R038/outcome.json','keys':['source_job_image_calls'],'value':0},
               {'path':'evidence/experiments/R038/outcome.json','keys':['eight_view_set','clips'],'value':8}],
 'sources':[{'path':s,'sha256':sha(APP/s)}for s in sorted(sources)]}
(BASE/'story.json').open('x',encoding='utf-8').write(json.dumps(story,ensure_ascii=False,indent=2)+'\n')
(BASE/'EDITORIAL.md').open('x',encoding='utf-8').write('# P011 寫作與覆核交接\n\n2026-12-07｜公開FB＋Threads草稿；作者尚未驗收、未發布。\n\n讀者：用AI製作2D角色動作的開發者。主題：受擊四相位如何回站，以及最後一向的實際恢復；不把一次前置失敗當產圖失敗。沿既有P010敘事與固定系列大主題，沒有冒充作者情緒或新美術接受。\n\nCodex整理與檢查、原Luna產raw、原Astra事實與圖卡覆核，作者決定接受和發布。source table和assertions在story，圖卡全是完整固定格及明示資料排版。既有作者文稿不改。\n\n來源強度：新E結果與其餘七向既有收據；時長與像素來源已驗，主觀1x、掌指及承重仍有未知。新生成1次，本篇配圖生成0次，六張PNG和一TXT同層。唯一重建命令：python -X utf8 sprite-pose-lab/evidence/publications/POSE-MOTION-P011/build.py。\n')
print(json.dumps({'post':'P011','cards':6,'new_image_calls_for_cards':0}))
