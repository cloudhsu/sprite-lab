"""L045: real common-neighbor study and rejected protected-RGB material patch."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    temporal=APP/'evidence/experiments/R038';material=temporal.parent/'R039'
    t=read(temporal/'outcome.json');r=read(material/'outcome.json');a=read(material/'checks/application.json')
    assert t['image_calls']==0 and r['image_calls']==1 and r['AI_rejected_material_candidates']==1 and r['AI_retained_material_candidates']==0
    assert a['mask_pixels']==1988 and a['actual_changed_pixels']==1987 and a['outside_mask_RGBA_changed_pixels']==a['alpha_changed_pixels']==0
    assert len(read(temporal/'checkpoints/C001/inventory.json')['files'])==115 and len(read(material/'checkpoints/C001/inventory.json')['files'])==201
    series=read(APP/'devlogs/series.json');assert max(int(s['post_id'][1:]) for s in series['entries'])==44
    title='握持接上了，跨格畫法還沒接上';folder=APP/'devlogs'/('L045_'+title);metadata=APP/'evidence/publications/LAYER-SERIES/posts/L045'
    folder.mkdir();metadata.mkdir()
    for name in ['assets','checks','reviews']:(BASE/name).mkdir()
    asset_rows=[]
    for source,name in [(temporal/'previews/ordered-upperbody-fixed-crop.png','actual-three-phase-upperbody.png'),
        (temporal/'previews/ordered-fullframes-light.png','actual-common-neighbor-frames.png'),
        (material/'previews/source-interior-mask-reading.png','actual-predeclared-material-mask.png'),
        (material/'previews/blade-material-fixed-crop.png','actual-material-rejection.png')]:
        dst=BASE/'assets'/name;shutil.copyfile(source,dst)
        asset_rows.append({'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'copy_only':True})
    crop=(510,315,625,555)
    for source,name in [(material/'inputs/F02-original1254.png','original-F02-steel-crop.png'),(material/'composites/F02-CANDIDATE.png','rejected-F02-steel-crop.png')]:
        im=Image.open(source).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);dst=BASE/'assets'/name
        bg.crop(crop).resize((345,720),Image.Resampling.NEAREST).save(dst)
        asset_rows.append({'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'same_native_crop':list(crop),'nearest_display_scale':3,'bbox_fit':False})
    save(BASE/'asset-receipt.json',{'status':'ACTUAL_ORDERED_STILLS_MASK_AND_REJECTED_RESULT','assets':asset_rows,'new_illustration_image_calls':0,
        'research_image_calls':1,'yellow_outline':'Predeclared materialregion annotation, not newbladeoutline','motion_modality':'Staticcards, not direct1xmotionvisualevidence'})
    heading='【'+series['theme']+'】'
    facebook=heading+'\n\n'+title+'\n\n'+'''握劍那一格終於能接回完整人物，接著把前後格放回來，才看出另一個問題：手沒有多斷一截，刀身的畫法卻接不上。

這次先固定同一張抬肘格、同一張啟斬格，中間分別放原握持和新的握持窗。兩段都用90、140、65毫秒，播完停在末格。這只是一段三格診斷，末尾重播回第一格的跳轉，不算自然動作。

Codex負責固定來源、合成與播放紀錄；Astra看原生圖和有序靜格。兩版都沒有看出新握持窗獨有的斷腕或脫柄，但舉劍過頭那格的刃面、護手和手臂墨線，比前後格更俐落。

這讓下一步縮小了範圍。我們原本的研究風格就要求清楚輪廓、兩階陰影，沒有理由先把新格模糊掉，所以改試前一格的刀身內部材質。

Astra先在原圖標出1,988個刀身內部像素，避開外墨線、刃尖、護手和握手。再從相鄰格取一塊真實鋼材小裁片，只作明暗配色參考，不拿來規定刀寬或姿勢。Luna沿用原會話產圖一次，沒有重抽；底層影像模型沒有公開。

模型回傳的整張圖，仍改到了指定區域以外。我們把原圖完整留下，另外記錄這些數值差異，最終只取固定區域內的顏色，不接管原圖透明度。

回貼後實際改了1,987個RGB像素，區域外的RGBA差異是0，全圖透明度差異也是0。原刀尖、外輪廓、護手和手都保住了，六層配方也能精確重播。

但材質還是退回。

刀身中央多出斷續亮紋，靠近護手的地方，新暗面沿斜線收住，露出一小塊較亮的舊底，看起來像貼片下端。上方也有較輕的亮痕。縮到512時接縫沒那麼醒目，兩段卻仍有相同的刀面與墨線落差，沒有足夠理由採用新材質。

這輪保住的是修改範圍，沒有保證範圍裡的畫法正確。原刀身保留，候選、失敗與遮罩都留下；不縮小遮罩或補畫一圈，把這次結果改成通過。

還有一件事先不急著下結論：不同姿勢下刀身看起來變細，可能有正常投影的成分。下一輪會先比較實圖和同相機3D的中段寬度，再決定該修哪一格。

Codex有記錄網頁實際播放與停止時間；Astra這次看的是有序靜格，所以1倍速是否流暢仍是未知。新材質沒有採用，完整八方向與使用者美術接受也還沒完成。
'''.strip()+'\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads=['1/3 '+heading+'\n\n'+title+'\n\nCodex固定同一前後格，只換中間握持窗；Astra看原生圖與有序靜格。沒看出新窗獨有斷接，卻看到兩版共用的刀面、墨線落差。接著Luna沿用原會話產圖一次，只試前一格刃內材質，沒有重抽。底層影像模型未公開。',
        '2/3 事前固定1,988個刀身內像素，保護刃尖、外線、護手和握手。只取回圖顏色、保留原透明度，實改1,987點RGB；區外RGBA和全圖alpha差異都是0。技術保護通過，材質卻在上下端出現接縫、中央多出斷續亮紋。Astra覆核後退回，保留原刀身。模型原圖的區外變動另存，沒有當作全圖服從。',
        '3/3 兩段只比較三格，設定90／140／65ms，播完停末格，重播回跳不當自然銜接。程式時戳能核順序，不能代替人眼流暢接受；本次AI只看有序靜格，1倍速感受仍未知。刀身變細也可能有正常投影，下一輪先量實圖與同相機3D寬度。沒有新正式八方向成果。 #精靈圖']
    assert all(len(x)<=420 for x in threads)
    payload=facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n'
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+payload.encode())
    asset=lambda name:{'path':(BASE/'assets'/name).relative_to(APP).as_posix(),'kind':'ACTUAL_RESEARCH_COMPARISON'}
    story={'number':45,'post_id':'L045','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),
        'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers',
        'source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],
        'problem':'新握持沒有新增斷接，三格卻看出共用刀面與墨線差異。','change':'固定前後格與時長，再只試刃內材質RGB。',
        'remaining':'新材質接縫退回；投影寬度待查，1倍速感受未知。','problem_remaining':'範圍保護通過，不等於內部明暗連續或動作流暢。',
        'steps':[['同鄰格，只換中間','90/140/65ms單次；末尾回跳不評為自然接縫。'],['只試預定刃內RGB','1,988px，原外輪廓與alpha保留，Luna只1call。'],['看接縫與共同落差','原生／三底／有序靜格；材質退回，原刀身保留。']],
        'lesson':['像素沒越界，畫法仍可能不合格。','共用問題不能怪到新的握持窗。','先查投影，不急著補寬或模糊。'],
        'evidence':[asset('actual-three-phase-upperbody.png')],'problem_evidence_caption':'實際有序三格：兩版共用前後格，只有中間握持窗不同；不是直接1倍速觀看。',
        'cover_evidence':asset('actual-common-neighbor-frames.png'),'cover_caption':'真實三格對照／非完整八格攻擊。','cover_kind':'研究有序靜格／非正式成果',
        'pair_evidence':[asset('original-F02-steel-crop.png'),asset('rejected-F02-steel-crop.png')],'pair_labels':['原刀身／保留','刃內材質候選／退回'],
        'comparison_caption':'同一115×240裁窗、3×顯示。只換內RGB，端部仍出現貼片接縫。',
        'flow_evidence':asset('actual-predeclared-material-mask.png'),'flow_caption':'黃色只標事前內區；原alpha241–254照留，不是新的刀身外輪廓。',
        'result_rows':[['實際產圖','1call／1raw，零重試；局部材質候選1張。'],['程式保護','實改1,987RGB點；外RGBA0／alpha0。'],['AI去留','上下端接縫與斷亮紋，候選退回。'],['動作接受','AI看有序靜格；1倍速與完整八方向未通過。']]}
    save(metadata/'post.json',story);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[story]})
    sources=[temporal/n for n in ['outcome.json','WORKFLOW.md','STATISTICS.md','checkpoints/C001/inventory.json','reviews/astra-final-review.json','checks/playback-browser.json','checks/visible-feature-report.json','previews/ordered-upperbody-fixed-crop.png','previews/ordered-fullframes-light.png']]
    sources += [material/n for n in ['outcome.json','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','contracts/trial-v1.json','checkpoints/C001/inventory.json','checks/raw-source-report.json','checks/application.json','checks/replay.json',
        'reviews/astra-final-review.json','reviews/astra-source-regions.json','reviews/astra-preflight-v1.json','reviews/astra-preflight.json','contracts/interpretation-v1.json','inputs/METHOD-after-0.28.snapshot.md',
        'previews/blade-material-fixed-crop.png','previews/source-interior-mask-reading.png','inputs/F02-original1254.png','composites/F02-CANDIDATE.png']]
    facts={'id':'L045-FACTS','status':'DRAFT_PENDING_INDEPENDENT_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],
        'observed':{'R038_image_calls':0,'R039_image_calls':1,'case_count':1,'threeframe_contrasts':2,'material_mask_pixels':1988,'changed_RGB_pixels':1987,'outside_RGBA':0,'alpha_changes':0,
            'AI_rejected_material_candidates':1,'AI_retained_material_candidates':0,'new_formal_frames':0,'new_eightframe_direction_animations':0,'owner_accepted':0},
        'audience':'2D遊戲開發者，已修單格但仍要查跨格一致性','promise':'用共同鄰格分開握持與畫風問題，再理解RGB保護為何不能認證材質',
        'structure':'單格接回→同鄰格對照→只試刃內材質→技術通過但AI退回→下一輪查投影',
        'roles':{'Codex':'來源／時長、RGB保護、原六層重組、軟體時戳與文圖','Luna':'同一既有會話R039僅1call；role gpt-6-luna，backingimageUNKNOWN','Astra':'來源區域、v1兩阻擋及v2精確預審、有序靜格材質退回；文圖待覆核'},
        'voice_basis':'既有同系列L044及作者原hashtags；未另檢索私人寫作資料','claims':'程序證據／有序靜格／1倍速感受分欄；未將共用刃寬差先判錯',
        'limits':['Onefixedcase，無一般勝率','AI只看有序靜格，1倍速未知','刃寬／原輪廓／手別／骨長等未新驗收','下一輪投影寬度尚未做'],
        'could_not_verify':['Underlyingimage modelnotexposed','Directhuman1xperceivedflow notobserved','Threeframecontrast notfull64animation'],
        'rights_privacy':'使用者授權本專案自製研究素材；公開七檔不含桌面、帳號、其他團隊畫面','publication':'DRAFT;noexternalposting','illustration_image_calls':0}
    save(BASE/'source-receipt.json',facts);save(metadata/'sources.json',facts)
    hist=BASE/'history/before-actual-result';hist.mkdir(parents=True);shutil.copyfile(BASE/'brief.json',hist/'brief.json')
    brief=read(BASE/'brief.json');brief.update(status='ACTUAL_RESULT_READY_FOR_INDEPENDENT_COPY_AND_SIX_CARD_REVIEW',R039_actual_art_result='REJECTED_MATERIAL_END_SEAMS_HIGHLIGHT_STREAKS; originalF02retained',source_count=len(sources))
    (BASE/'brief.json').write_bytes((json.dumps(brief,ensure_ascii=False,indent=2)+'\n').encode())
    save(BASE/'handoff.json',{'mode':'Newactualcase draft localseriesonly','writer':'root','reviewer':'existing /root/astra_art_review','author_approver':'User;notreviewed','audience':facts['audience'],'reader_question':facts['promise'],
        'materials':'source-receipt.json actual'+str(len(sources))+'sourcehashes,asset-receipt.json;R038115/R039201frozenfiles','format':'OneUTF8BOMTXT FB+threeThreads;6PNG1080x1350flat',
        'style':'TraditionalChinese,connecteddevelopmentdecisions,existinghashtags','threads_editorial_budget':'<=420Pythoncharacters,notplatformlimitclaim','source_limits':facts['limits'],
        'must_preserve':'Old44posts308TXT/PNG plusrootTXT;01–06FB/Threadspublishedunchanged','next':'Render6cards;independentactualcopyandvisualreview;registerdraftonly'})
    parent=BASE.parent/'DEVLOG-20261128-R036';shutil.copyfile(parent/'render.html',BASE/'render.html')
    (BASE/'render-cards.mjs').write_bytes((parent/'render-cards.mjs').read_text('utf-8').replace(parent.name,BASE.name).encode())
    print(json.dumps({'status':'L045_ACTUAL_CASE_DRAFT_READY','sources':len(sources),'new_illustration_calls':0,'research_image_calls':1,'six_cards':'PENDING'}))


if __name__=='__main__':main()
