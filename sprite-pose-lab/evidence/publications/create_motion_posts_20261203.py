from pathlib import Path
import json,hashlib
APP=Path('sprite-pose-lab').resolve();PUB=APP/'evidence/publications';BASE=PUB/'POSE-MOTION-P007-P009';BASE.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
THEME='2D 精靈圖研究｜骨架引導整圖實驗';TAGS='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
helper='evidence/publications/POSE-R001-P001/build.py';renderer='evidence/publications/POSE-R003-P002/build_v2.py'
def pair(a,b):return [{'path':p,'box':[58+i*504,345,460,450]}for i,p in enumerate([a,b])]
def labels(a,b):return [{'text':t,'xy':[58+i*504,295],'size':27,'width':460}for i,t in enumerate([a,b])]
def card(title,a,b,la,lb,t1,t2,footer=None):
 c={'title':title,'images':pair(a,b),'text':labels(la,lb)+[{'text':t1,'xy':[58,835],'size':31},{'text':t2,'xy':[58,1030],'size':28}]}
 if footer:c['footer']=footer
 return c
def trip(title,paths,t1,t2):return {'title':title,'images':[{'path':p,'box':[58+i*328,345,306,450]}for i,p in enumerate(paths)],'text':[{'text':'吐氣末　→　過渡　→　吸氣峰','xy':[58,290],'size':29},{'text':t1,'xy':[58,835],'size':31},{'text':t2,'xy':[58,1030],'size':28}]}
def write(post,title,folder,facebook,threads,cards,sources,checks):
 b=PUB/f'POSE-MOTION-{post}';b.mkdir(exist_ok=True)
 if (b/'story.json').exists():return
 build='''from pathlib import Path
import importlib.util,json,math
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
s=json.loads((BASE/'story.json').read_text(encoding='utf-8'))
for c in s['assertions']:
 value=json.loads((APP/c['path']).read_text(encoding='utf-8'))
 for key in c['keys']:value=value[key]
 if isinstance(c['value'],float):
  if not math.isclose(value,c['value'],abs_tol=1e-8):raise ValueError('Numeric evidence changed')
 elif value!=c['value']:raise ValueError('Evidence assertion failed')
spec=importlib.util.spec_from_file_location('pose_v2',BASE.parent/'POSE-R003-P002/build_v2.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.main(BASE)
'''
 (b/'build.py').write_text(build,encoding='utf-8')
 sources=set(sources)|{helper,renderer,(b/'build.py').relative_to(APP).as_posix()}
 sources.update(im['path']for c in cards for im in c.get('images',[]))
 story={'post_id':post,'number':int(post[1:]),'theme':THEME,'title':title,'folder':folder,'status':'draft','footer':'AI生成研究圖／實測資料｜作者尚未驗收','facebook':'【'+THEME+'】\n\n'+title+'\n\n'+facebook+'\n\n'+TAGS,'threads':threads,'cards':cards,'counts':{'facebook_characters':len(facebook),'threads_characters':[len(t)for t in threads],'new_image_calls_for_cards':0},'assertions':checks,'sources':[{'path':p,'sha256':sha(APP/p)}for p in sorted(sources)]}
 with (b/'story.json').open('x',encoding='utf-8')as f:json.dump(story,f,ensure_ascii=False,indent=2);f.write('\n')
 (b/'EDITORIAL.md').write_text(f'# {post} 編輯與覆核包\n\n2026-12-03｜新草稿，Facebook／Threads；讀者是使用AI製作2D遊戲動作的開發者。\n\n主承諾：{title}。文稿以本輪實際失敗、改善和原Astra可見判讀為界；不推一般成功率。原Luna只產raw，Codex組織導引、匯出及量測，原Astra獨立覆核；美術接受由作者決定。\n\n材料：story.json列可讀相對路徑、SHA與數字斷言，cards皆真實研究來源／明示衍生或資料排版，沒有模型新造示意。延續作者指定的既有P006敘事方式與固定hashtag，沒有覆寫原作者稿。\n\n未知：不可見掌指／握持、遊戲尺寸主觀觀感、未公開底層模型與純推論費用。文稿各自主張只涵蓋已記錄案例。\n\n尚待：原Astra文圖事實審查；作者尚未驗收、未發布。既有1–6稿和發布ledger保留。單一重建命令：python -X utf8 '+(b/'build.py').relative_to(APP.parent).as_posix()+'。\n',encoding='utf-8')
 print(post,len(cards),'sources',len(sources))
old='evidence/experiments/R006/exports/NW/raw-cells/';raw19='evidence/experiments/R019/exports/atk02/NW/native-cells/';cal19='evidence/experiments/R019/derived-common-calibration/NW/';bad12='evidence/experiments/R012/exports/atk02/NW/native-cells/';bad21='evidence/experiments/R021/exports/atk03/NW/native-cells/'
fb='''原本想把第一段揮劍接到第二段，再接第三段。每段單看都像一個動作，切換時人物卻忽然變大，腳也換了位置。

Codex先查3D底稿。最早只是沿用姿勢參數，重新算手肘後，關節位置仍有差；後來改成直接保留前段末姿的完整網格與關節，讓下一段第一姿真的相同。但原Luna重新畫出的2D人物，還是沒有自動沿用相同尺度。底稿接得上，不代表成圖接得上。

這次的修法分成兩件事。生成時加入同視角、同姿勢的完整人物作參考，讓起手的劍側和服裝有更明確的上下文；回圖後，另外保留一份衍生動畫，只從第一格估一組等比縮放和平移，整段六格都用同一組數值。

校準選的是可見髮色、腰帶和兩隻鞋底的影像位置，不是假裝量到了骨頭。這組可見代理的最大殘差約3.35像素；沒有參與擬合的護手，再請Astra獨立比對，位置也接近前段。反向橫掃的收尾這次比較能讀出來，原圖和變換配方都保留。

關鍵是沒有每格各自找中心、拉長手臂或縮短劍。若同一個變換仍接不起來，就留下缺陷。

第三段正好暴露這個限制：同一張九宮格裡，第三格到第四格的靴底突然上移約26像素。前後又往不同方向跳，一個全段變換沒辦法同時解決，所以沒有拿逐格補位把它藏起來。

這是Codex整理導引與校準、原Luna產圖、Astra覆核的一個實際案例。單一矩陣改善了這段候選的接點，沒有因此證明所有方向都適用。後續會把排列問題另立試驗，這版也還沒完成作者美術驗收。'''
threads=[f'1/3 【{THEME}】\n\n骨架接對了，人物為何還會跳？\n\n3D直接沿用前段末姿的完整網格與關節，2D回圖還是會忽然變大。Codex先核底稿，再請原Luna產人物、Astra看接點。', '2/3 這次只從第一格的髮色、腰帶和兩隻鞋底，估一組等比縮放與平移，整段六格共用。可見代理最大殘差約3.35像素；護手另作未參與擬合的核對。\n\n它是影像校準，不是骨長驗證，原圖也沒有被覆寫。', '3/3 第三段另有跨列時靴底上移約26像素的問題。一個全段矩陣解不了內部往不同方向跳，就留下失敗，繼續查排列；沒有逐格補位。\n\n本候選接點有改善，不推一般成功率，作者尚未驗收。 #精靈圖']
cards=[card('骨架接對了，人物還是會跳',old+'F06.png',bad12+'F01.png','前段末姿','下一段原始回圖','同一目標姿勢重新產圖，人物大小與起手關係仍可能改變。','這兩張沒有為了並排比較而逐格校準。'),card('精確姿勢，只是生成的起點',bad12+'F01-guide.png',bad12+'F01.png','生成參照／色塊','AI人物回圖','完整世界網格與關節的接點可核對，成圖仍要另看。','底稿正確不能直接轉成手別、尺度或動畫接受。','3D導引與AI回圖｜用途分開｜作者尚未驗收'),card('一組變換，整段六格共用',raw19+'F01.png',cal19+'F01.png','原始固定格窗','全段共享校準衍生','等比與平移只從第一姿估一次，其餘五格用相同矩陣。','原圖不覆寫；髮、腰帶、鞋底是可見代理，不是骨頭。'),card('橫掃的後半段也要成立',cal19+'F04.png',cal19+'F06.png','出劍相位','隨揮末姿','Astra支持這段反向橫掃尾段可讀，能作下一段的姿勢參考。','最大擬合代理殘差約3.35px；掌指與隱藏握持另記。'),card('有的跳動，一組矩陣救不了',bad21+'F03.png',bad21+'F04.png','第三格／列末','第四格／換列','靴底影像上移約26px，前後接點還往不同方向偏。','本例未用逐格置中修平，原失敗留作下一輪輸入。'),card('留下原圖，也留下判斷依據',old+'F06.png',cal19+'F01.png','前段末姿','校準後下一段首姿','護手沒有參與擬合；Astra另核可見位置，接點有支持。','這是一個候選的改善，沒有宣稱全方向成功或已經驗收。')]
write('P007','骨架接對了，人物為何還會跳','P007_骨架接對了_人物為何還會跳',fb,threads,cards,['evidence/experiments/R012/outcome.json','evidence/experiments/R019/outcome.json','evidence/experiments/R021/outcome.json',cal19+'recipe.json'],[{'path':'evidence/experiments/R019/outcome.json','keys':['actual_image_calls'],'value':1},{'path':cal19+'recipe.json','keys':['per_frame_fitting'],'value':False}])
# Eight idle views: ten actual calls including two rejected original pilots.
b='evidence/experiments/R020/exports/idle/';c='evidence/experiments/R022/exports/idle/';n='evidence/experiments/R022/derived-column-recovery/N/'
fb='''我希望待機看得出站著呼吸，只有站著或整個人上下移動，還不夠。

Codex先做三個來源姿勢：吐氣末、過渡、吸氣峰，再用過渡格回到吐氣。播放是A、B、C、B，分別停700、400、500、400毫秒，一輪兩秒。這樣能把呼吸節奏和真正產出的圖數分開記。

最先讓原Luna產的兩個方向，人物都被放大到鞋底伸進下一排。西北向還像整個身體往上移，不能只因三張不同就說有呼吸。

下一輪改給完整的人物站姿，在固定格子裡重複出現，另外一張3D圖才負責胸廓、肩背和衣服的呼吸變化。目的很直接：讓模型同時看到人物應該有多大，以及這幾格到底要改哪裡。它仍然重新產完整人物，沒有把胸口貼圖貼上去。

西、西北先有了可辨的胸背變化，鞋底也穩定，再請Astra逐批看其餘六向。這次八方向都有診斷動畫；正面肩甲微抬，側面胸前輪廓展開，背面看肩背，不能用同一個畫面位置檢查全部方向。

北向仍有一個需要留下的失敗：鞋底跨出原九宮格。因為三個人物各自留在獨立直欄，Codex先把整條原始欄完整保留、拼回核對，再另外做一個全段共用的等比和平移衍生版。沒有每格各自搬腳，原九宮格的越格失敗也沒改成通過。

這段待機合計10次回圖，包含最早兩張失敗；後來八向每向三個來源，組成32次播放曝光。北向衍生處理沒有新增產圖呼叫。

Astra確認目前八向有可見呼吸和足位穩定的診斷依據，幾個過渡格仍偏弱，透明邊旗標也保留。Codex已在同一網頁跑過八向循環，遊戲尺寸下的呼吸感仍待我實際驗收。'''
threads=[f'1/3 【{THEME}】\n\n待機要呼吸，先讓鞋底站穩。\n\n我希望看到胸背與衣服的呼吸變化。原Luna最初兩張卻把人物放大到鞋底跨格，西北還像整身上移。Codex保留失敗，Astra逐批覆核。','2/3 改給固定格裡的完整人物站姿，另用3D圖指定胸廓、肩背的變化。\n\n三個來源按A–B–C–B播放，700／400／500／400毫秒，一輪兩秒。八向都有診斷動畫，不把32次曝光算成32次產圖。','3/3 合計10次回圖，含最早兩次失敗。北向另保留完整直欄，用同一矩陣處理三姿；原九宮格越格仍是失敗，衍生處理0次新產圖。\n\nAstra支持目前可見呼吸／足位的診斷使用；過渡偏弱、透明邊和遊戲觀感仍要看，作者尚未驗收。 #精靈圖']
cards=[trip('待機要呼吸，先讓鞋底站穩',[b+'W/native-cells/F01.png',b+'W/native-cells/F02.png',b+'W/native-cells/F03.png'],'完整人物生成的三姿，側面胸前外套逐步展開。','A–B–C–B；700／400／500／400ms，一輪2秒。'),card('最初兩張：鞋底跑進下一排','evidence/experiments/R014/checks/idle/W/teal-atlas.png','evidence/experiments/R014/checks/idle/NW/teal-atlas.png','西向原始整張','西北原始整張','兩張都有實色靴底跨列；西北還出現整身上移。','保留完整raw與原窗，沒有把越格像素清掉。'),card('人物管大小，3D管呼吸變化','evidence/experiments/R020/guides/idle/W/volume-atlas.png','evidence/experiments/R020/guides/idle/W/breath-volume-atlas.png','完整人物定位模板','獨立3D動作參照','原Luna看到兩種用途：固定比例與邊界、指定胸背呼吸。','最後仍生成整個人物，沒有在最終圖貼換胸部。','生成參照排版｜人物模板與3D導引｜非最終回圖'),trip('正面也要有胸肩變化',[c+'S/native-cells/F01.png',c+'S/native-cells/F02.png',c+'S/native-cells/F03.png'],'吸氣峰肩甲微抬，上胸輪廓展寬；靴底三格均y406。','這是影像位置與可見變化，不代表掌指或承重已認證。'),card('北向：原越格與衍生版分開','evidence/experiments/R022/checks/idle/N/teal-atlas.png',n+'teal-three-phases.png','原九宮格／越格失敗','保留整欄後的衍生','完整直欄能逐RGBA拼回原圖，再用一個矩陣處理三姿。','沒有逐格搬腳；原版仍FAIL，衍生0新增產圖。'),trip('八方向完成診斷，觀感仍要看',[c+'SW/native-cells/F01.png',c+'SW/native-cells/F02.png',c+'SW/native-cells/F03.png'],'西南臉維持左前，近側手空著，肩胸呼吸變化較小。','10次回圖含2次最初失敗；後8向24來源／32曝光。')]
write('P008','待機要呼吸，先讓鞋底站穩','P008_待機要呼吸_先讓鞋底站穩',fb,threads,cards,['evidence/experiments/R014/outcome.json','evidence/experiments/R020/outcome.json','evidence/experiments/R022/statistics.json','evidence/experiments/R022/reviews/astra-idle-NE-E-A01.md',n+'recipe.json','evidence/production/MOTION-002-20261203/checks/browser-stage-A02/receipt.json'],[{'path':'evidence/experiments/R022/statistics.json','keys':['image_calls'],'value':6},{'path':'evidence/experiments/R020/outcome.json','keys':['actual_image_calls'],'value':2},{'path':'evidence/experiments/R014/outcome.json','keys':['actual_image_calls'],'value':2},{'path':'evidence/production/MOTION-002-20261203/checks/browser-stage-A02/receipt.json','keys':['idle_directions'],'value':8},{'path':n+'recipe.json','keys':['model_calls'],'value':0}])
# Pin one immutable measurement snapshot; do not claim the live total stops here.
measure='evidence/measurements/GENERATION-TIMING-20261203/M-20261203T031606201067Z.json';m=json.loads((APP/measure).read_text(encoding='utf-8'));count=m['counts'];tool=m['timing_seconds']['builtin_wrapper'];assert count['raw_atlases']==19 and count['exported_native_cells']==82
fb=f'''做精靈圖時，一次產出八個姿勢，很容易順手記成八次成功。但那其實只有一次模型呼叫，而且八格可能一起帶著同一個錯誤。

這次請Codex把產圖數量和時間補進同一個檢視器。原Luna仍用同一個角色會話產圖，Astra核對量測邊界；不靠印象估秒數。

工具本身有開始與回傳事件。Codex用同一個呼叫ID接起兩個時間，再核對收回的原圖hash。另列從派工到工具回傳、從派工到原圖收存的時間，因為會話恢復、讀參照和收圖，也會花時間。

這篇固定取19次已回圖的快照。內建產圖工具平均{tool['mean_s']:.2f}秒、中位數{tool['median_s']:.2f}秒，19次累計{tool['total_s']:.2f}秒。這包含工具等待和執行開銷；未公開的純底層推論時間與費用仍不知道，不能拿角色名稱猜圖片模型或價格。

數量也拆開看。這19張回圖宣告89個來源窗，當時已有82個固定窗匯出；差的七個來自一張要求8比1、實際只回3比1的圖。那次有回圖也花了時間，卻不符合事前的正方格切圖契約，所以停下來，不猜格子、不少算失敗呼叫。

後續若用保留原圖的零生成衍生方法研究，它也不會再多算一次模型成功。原始回圖、抽格、播放曝光、程式旗標、AI覆核和作者接受，繼續用各自的分母。

這份快照只是製作中的一個截點，後續新呼叫會追加新紀錄。進行中的工作沒有最終耗時；工具已返回卻還沒收存圖，也另外列出。

原本說多產幾張沒關係，現在也能看清楚：多花的呼叫究竟換來可用動作，還是換來需要診斷的失敗。回圖速度已經能量，人物和動畫的美術接受仍要另看。'''
threads=[f'1/3 【{THEME}】\n\n一次回圖，不等於八次成功。\n\nCodex補上工具開始／返回的同ID量測，原Luna照原會話產圖，Astra核對分母。固定取19張回圖快照，工具平均{tool["mean_s"]:.2f}秒、中位數{tool["median_s"]:.2f}秒。','2/3 工具耗時、派工到結果、派工到收存分開。前者也包含工具等待／開銷，未公開的純推論秒數、底層模型和費用仍不知道。\n\n這19張宣告89個來源窗，當時匯出82格；另一張版型不符，七格沒有猜切，仍計那一次呼叫與時間。','3/3 進行中不填最終秒數；回圖、抽格、播放曝光、程式旗標、AI覆核和作者接受各自計數。\n\n零生成衍生也不多算模型成功。這是製作中的固定快照，後續持續追加，回圖快不代表美術已驗收。 #精靈圖']
raw29='evidence/experiments/R029/attempts/POSE-R029-ATK03-NW-A01/raw.png'
cards=[card('一次回圖，不等於八次成功','evidence/experiments/R020/attempts/POSE-R020-IDLE-W-A01/raw.png',b+'W/native-cells/F03.png','一次工具回圖／三個來源','其中一個吸氣來源','一張圖集是一個模型樣本；來源窗、曝光和接受另計。','本卡來自真實回圖，沒有為說明而新增產圖。'),{'title':'工具秒數，從同ID事件算','images':[],'text':[{'text':f'已回圖快照：{count["raw_atlases"]}次','xy':[58,340],'size':48},{'text':f'工具平均：{tool["mean_s"]:.2f}秒\n工具中位：{tool["median_s"]:.2f}秒\n工具累計：{tool["total_s"]:.2f}秒','xy':[58,490],'size':44},{'text':'工具開始→同ID回傳；含工具等待與開銷。','xy':[58,900],'size':32},{'text':'純底層推論秒數與實際費用未公開；不猜價格。','xy':[58,1070],'size':29}],'footer':'實際事件資料排版｜固定19筆快照｜非完整專案總數'},card('收存時間，與模型時間分開',raw19+'F01.png',cal19+'F01.png','模型回圖固定窗','0生成的校準衍生','派工→工具返回，另含角色恢復與讀參考；派工→收存再含收圖。','後續衍生不多算模型呼叫，整段工作時間也不等於逐次加總。'),{'title':'版型錯了，也有一次真實耗時','images':[{'path':raw29,'box':[58,340,964,400]}],'text':[{'text':'要求3344×418，實得2172×724','xy':[58,810],'size':35},{'text':'8:1要求回成3:1；依契約保留raw、停止原生正方格抽取。','xy':[58,930],'size':31},{'text':'這次呼叫與秒數保留，不以無法抽格為由從分母消失。','xy':[58,1100],'size':28}],'footer':'實際版型失敗回圖｜原圖未改｜作者尚未驗收'},card('呼叫數與可用格數，要分開',c+'S/native-cells/F03.png','evidence/experiments/R023/exports/move/E/native-cells/F01.png','透明人物候選','帶半透明殘底的失敗','19張回圖宣告89窗，當時82個固定窗已匯出；匯出仍不等於品質通過。','未驗收、未知品質、程式旗標和失敗原因分開保存。'),card('能量測，才能比較改善成本',cal19+'F06.png','evidence/experiments/R030/derived/NW/F01.png','前段校準末姿','下一段零生成衍生首姿','回圖、處理、修補、覆核各自留紀錄，不把曝光重用算新產圖。','本篇固定快照，製作仍繼續；平均值旁另顯示已返回樣本數。')]
write('P009','一次回圖，不等於八次成功','P009_一次回圖_不等於八次成功',fb,threads,cards,[measure,'evidence/experiments/R029/outcome.json','tools/measure_generation_timing.py'],[{'path':measure,'keys':['counts','raw_atlases'],'value':19},{'path':measure,'keys':['counts','exported_native_cells'],'value':82},{'path':measure,'keys':['timing_seconds','builtin_wrapper','mean_s'],'value':tool['mean_s']}])
print('created three unpublished stories,18real-evidence cards,0newimagecalls')
