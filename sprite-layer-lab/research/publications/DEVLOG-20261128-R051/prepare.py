"""L054: eight-direction integration coverage versus local visual evidence."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    study=APP/'evidence/experiments/R051';cp=study/'checkpoints/C001/inventory.json';iv=read(cp)
    for row in iv['files']:assert sha(study/row['path'])==row['sha256']
    facts=read(study/'outcome.json');c=facts['counts'];assert (c['AI_unique_pose_reviews'],c['AI_facet_slots'],c['AI_explicit_D_unique_pose_rows'],c['AI_explicit_D_facets'])==(56,336,17,19)
    series=read(APP/'devlogs/series.json');assert max(int(v['post_id'][1:]) for v in series['entries'])==53
    title='八方向組好了，哪些地方還沒過？';folder=APP/'devlogs'/('L054_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L054';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    assets=[]
    for name in ['eight-directions-F02.png','eight-directions-F05.png']:
        src=study/'previews'/name;dest=BASE/'assets'/name;shutil.copyfile(src,dest);assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'Exact byte copy of actual integrated eight-direction diagnostic board'})
    out=Image.new('RGBA',(720,440),'#eef2ef');font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19)
    for i,(background,label) in enumerate([('light','S/F02 淺底：原有布角'),('teal','S/F02 青底：原有布角')]):
        src=study/'previews'/('S-shoulders-'+background+'-F01-F04.png');im=Image.open(src).convert('RGBA');out.alpha_composite(im.crop((360,490,720,870)),(360*i,50));ImageDraw.Draw(out).text((360*i+8,10),label,font=font,fill='#223344');assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'operation':'Native diagnostic pixels from INTEGRATED F02 tile, crop[360,490,720,870], translated into explanatory board; no sprite retouch'})
    dest=BASE/'assets/S-F02-two-backgrounds.png';out.save(dest);assets.append({'output':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'Two real background views; not before/after'})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''前面分別調過東北、西北的肩甲，這次把它們放進同一組八方向攻擊，終於可以沿各方向逐格看，也能把相同動作相位橫著比較。

但這份整合要先說清楚來源：只有兩個方向採用先前驗過的肩甲政策，其餘六個方向沿用原圖。這輪沒有請Luna產新圖，也沒有再改人物像素、圖層位置或疊序。Codex負責固定來源、重播與網頁檢查，Astra沿原會話獨立看完整姿勢。

每向八次曝光，最後一格回用第一格，所以八方向共有56個不同姿勢。全部重新合成後，結果都與各自選定的來源逐像素、逐檔一致。這能證明整合沒有偷改素材，仍不能保證原圖裡的手掌、靴子和握持都畫對。

這次沒有只挑最好看的幾格，而是把56個姿勢各拆成六個觀察欄：肩甲袖口、持劍臂、握持與刃柄、空手掌向、靴子畫面位置、動作相位。Astra明確標出的問題落在17個方向格、19個欄位；同一格可能有不只一個問題。這不是全部缺陷數，也不是產圖失敗率。

例如南向第二格，肩下仍露出尖布角與斜色線，換淺底或青底都看得到。北向主斬格雖有前踏，後視的劍仍偏向舉在上方，動作讀起來和蓄力太接近。前者接著要追是哪一層供色，後者要分開查姿勢和投影，現在都還沒修好。

看得見的靴位也只支持它在畫面上的位置。腳的解剖左右、空手的真實掌向、被遮住的握持和實際承重，證據不足就保留未知，不因整包出檔成功而算通過。

檢視器也補了一個會誤導判讀的地方：地面線要用當格自己的有效資料，不能借首格的線。首格資料缺失時，只省略和首格的比較，仍留下有效的當格線與錨點。這些線是比較基準，並不表示鞋底真的承重。

播放則依攻擊動作規格分開：主版本單次播放745毫秒，最後一格曝光完才停；循環另外標成診斷用途。逐格解碼、格序和停止狀態都有查，一倍速實際觀感仍待確認，我還沒驗收人物圖。

這輪最大的收穫，是整包能追溯後，弱點也有了明確位置。下一步先從南向第二格的布角做小規模來源對照，確認供色者再改遮擋，保留這份八方向整合當基準。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n兩個方向用先前肩甲政策，六個方向保留原圖；這輪Luna沒有產新圖。Codex重播來源與檢視器，Astra逐看56個不同姿勢。八向能組起來，還要逐項確認畫面。',
    '2/3 每姿勢拆六個觀察欄，共336欄。明標問題落在17個方向格、19欄，並非全部缺陷或生成失敗率。南向第二格仍有腋下布角；北向主斬的劍姿也不夠好讀。手別、左右靴和承重證據不足，繼續留未知。',
    '3/3 地面線改讀當格有效資料；首格缺資料只省比較，不清掉當格線。主攻擊745ms單次播完才停，診斷循環另選。一倍速觀感待實看，我還沒驗收；下一步先追南向第二格的供色圖層，再做局部對照。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_EIGHT_DIRECTION_DIAGNOSTIC'}
    s={'number':54,'post_id':'L054','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],
    'problem':'八方向能重播，原有畫面問題仍要逐格追。','change':'先分清採用來源，再把完整姿勢拆成可查項目。','remaining':'掌向、左右靴與承重未認證；一倍速觀感待確認，作者尚未驗收。','problem_remaining':'南向第二格布角仍在，供色圖層尚待定位；作者尚未驗收。',
    'steps':[['固定來源與播放','兩向肩甲政策＋六向原圖；主一次、另診斷循環。'],['全姿勢分項看','56個姿勢各六欄；可見支持、問題與未知分開。'],['先定位下一個缺口','南向第二格先查供色層，再決定遮擋試驗。']],
    'lesson':['整合來源要逐方向說清楚。','重播一致，仍要逐項看畫面。','未知留下，下一輪才有目標。'],
    'evidence':[asset('S-F02-two-backgrounds.png')],'problem_evidence_caption':'同一南向第二格，淺底／青底實際局部圖；不是修正前後。',
    'cover_evidence':asset('eight-directions-F05.png'),'cover_caption':'主斬相位的八方向實際整合；只兩向沿用已驗肩甲政策，其餘六向保留原圖。','cover_kind':'真實八向診斷整合／作者尚未驗收',
    'comparison_rows':[['來源政策','兩向用既有肩甲改善，六向保留原圖。'],['覆核範圍','56個不同姿勢，共336個觀察欄。'],['明標問題','17個方向格、19欄；不是缺陷總數。'],['仍未知','手別、左右靴、遮擋與承重未認證。']],
    'flow_evidence':asset('eight-directions-F02.png'),'flow_caption':'實際蓄力相位對照；來源與人物位置保留。',
    'result_rows':[['素材重播','兩組各64曝光，逐檔與選定來源一致。'],['播放檢查','主一次745ms；另有診斷循環。'],['保留問題','南向布角、北向主斬辨讀等仍在。'],['下一步','先查布角供色層，作者尚未驗收。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[study/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','READSIDE.md','outcome.json','contracts/trial-v1.json','contracts/AD004-current-without-base.json','contracts/AD005-display-window-provenance.json','reviews/art-matrix.json','reviews/astra-package.json','checks/composition.json','checks/animation-export.json','checks/viewer-browser.json','checks/ground-browser.json','checks/default-entrypoint.json','checks/replay.json','checkpoints/C001/inventory.json']]
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'counts':c,'limits':['2existingpolicies+6originaldirections not8newimprovements','56uniqueAIposes and336facets not336anatomycertifications','17rows19Dfacets notexhaustivefailurecount','S/F02sourceattribution notyetdone','0imagecalls; no newmodelinformation','OwnerNOT_REVIEWED; live1xUNKNOWN'],'voice_basis':'Existing connected development series and unchanged owner hashtags','new_illustration_calls':0,'reel':'NOT_REQUESTED_USER_ONE_TXT_SIX_PNG','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST'}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assets,'new_illustration_calls':0,'concept_art':False})
    old=BASE.parent/'DEVLOG-20261128-R049-R050';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L054_PREPARED','sources':len(sources),'image_calls':0,'input_inventory_sha256':sha(cp)}))
if __name__=='__main__':main()
