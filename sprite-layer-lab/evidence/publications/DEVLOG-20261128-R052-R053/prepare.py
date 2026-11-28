"""L055: two distinct causes and a limited same-parent alpha repair."""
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
    diagnostic=APP/'evidence/experiments/R052';study=APP/'evidence/experiments/R053'
    for folder in [diagnostic,study]:
        iv=read(folder/'checkpoints/C001/inventory.json')
        for row in iv['files']:assert sha(folder/row['path'])==row['sha256']
    facts=read(study/'outcome.json');c=facts['counts'];assert (c['art_frame_candidates'],c['mask_points'],c['RGBA_changed_points'],c['mask_outside_changes'])==(1,65,65,0)
    sample=next(v for v in read(diagnostic/'checks/source-attribution.json')['fixed_samples'] if v['xy']==[530,587]);assert (sample['original_split_back'][3],sample['original_split_front'][3],sample['split_over_no_BODY'][3],sample['complete_RIGHT'][3])==(100,153,193,252)
    series=read(APP/'devlogs/series.json');assert max(int(v['post_id'][1:]) for v in series['entries'])==54
    title='袖子上的斜線，竟然是合成出來的';folder=APP/'devlogs'/('L055_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L055';meta.mkdir()
    for name in ['assets','checks','reviews']:(BASE/name).mkdir()
    assets=[]
    for name in ['sleeve-band4x-teal.png','wholebody512.png','three-phases512.png']:
        src=study/'previews'/name;dest=BASE/'assets'/name;shutil.copyfile(src,dest);assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'Exact bytecopy ofactual partialrepair diagnostic'})
    src=diagnostic/'previews/attribution4x-teal.png';im=Image.open(src).convert('RGBA');font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19)
    for name,columns,row,labels in [('whole-socket-omit.png',[0,1],0,['原圖：布角與斜線同時在','省整袖座：去尖角卻開新洞']),('split-first.png',[1],1,['先分前後片，再各自放大']),('complete-parent.png',[0],1,['同座標完整右臂父來源'])]:
        out=Image.new('RGBA',(500*len(columns),410),'#007f7f');draw=ImageDraw.Draw(out)
        for i,col in enumerate(columns):out.alpha_composite(im.crop((col*500,row*410+45,(col+1)*500,row*410+405)),(i*500,45));draw.text((i*500+5,7),labels[i],font=font,fill='white')
        dest=BASE/'assets'/name;out.save(dest);assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'Copyactualnative4xdiagnosticart pixels,replaceheaderaboveart only; no sprite retouch'})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''上次整包檢查後，先回頭處理南向第二格。肩甲下有一個尖布角，橫著的袖子上又有一條斜線。兩個地方靠得很近，查完才發現來源完全不同。

Codex固定原圖、座標和圖層順序，逐層累加，再每次只移開一層。Astra沿原會話核原生位置與三種底色。尖角的三個取樣點都來自袖座，但整片移掉後，肩頸附近反而露出新的背景孔，所以這張省略圖只能幫忙定位，不能拿來當修正版。

袖子上的斜線則更有意思。它有一部分已經包在較早的合成圖裡，另一部分還能直接追到右臂前後片。那五個線上取樣點，身體層都是透明，斜線不是被身體遮出來的。

往前追到分片程式：先在512畫布把完整右臂切成互補的前後兩片，再分別放大到1254，最後疊回人物。原尺寸相加可以精確還原，放大後的半透明交界再做alpha疊合，卻會漏出底色。

其中同一點，後片透明度數值100、前片153，疊起來是193；完整右臂在那裡原本是252。完整父來源的袖面連續，舊前後片疊回去就能重現那條線。換淺底是亮線，換青底又透出青色，這次才找到它為什麼一直看起來不對。

接著另立一個小對照，只選已確認沒有身體、袖座、銀甲供色的袖面內帶，共65點。完整父右臂還在同座標，便把這65點的RGBA抽成一層；原本三個承載層先清掉相同位置，再放回完整袖面。

這格由六層控制變成七層候選。最後仍從新透明畫布組合，65點內逐值等於完整父件，範圍外逐值等於原圖。原來源的透明度248到252照留，沒有一律補成255；手、劍、袖下暗輪廓、尖布角和胸側空隙也都保留。

這輪Luna沒有產新圖，只做了一個局部候選。Astra看三底後，中央斜線確實減弱，未見新方斑、橫縫或袖緣破口。但兩端短線還在，中央淡下後反而更像兩小段；腋下尖角也還沒修，縮到512看全身，差異很小。

前後仍用同一張站姿和舉劍格，只替換中間這格。三次曝光90、90、140毫秒，動畫解碼與網頁單次停止都有檢查；它只是前三格診斷，一倍速閃色、完整南向八格和人物美術仍待確認，我還沒驗收。

這次有價值的地方，是把衣服形狀與圖層合成的缺口分開了。先找到供色者，才知道哪一段能回用完整父圖。接下來查剩下兩端的供色和輪廓責任，保留這個65點版本當對照，繼續沿證據改。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n南向第二格的尖角來自袖座，整片刪掉卻會在肩頸開洞。斜線則追到右臂前後片各自放大後的半透明交界。Codex查來源與運算，Astra核原生圖和三底，本輪Luna沒有產新圖。',
    '2/3 同一點，後片alpha100、前片153，疊完193；完整右臂原本252。另鎖65點無其他層供色的袖內帶，回用同座標完整父RGBA。三承載層先清同點，再另層貼回；罩內等父、罩外零差，原透明度照留。',
    '3/3 一個局部候選，中央斜線減弱，未見新方斑或袖緣缺口；兩端殘線與腋下尖角仍在，512全身差很小。三格90/90/140ms只供診斷，完整南向和一倍速閃色待驗，我還沒驗收。接著先查殘端來源，不擴這版遮罩。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda name:{'path':(BASE/'assets'/name).relative_to(APP).as_posix(),'kind':'ACTUAL_SOURCE_ATTRIBUTION_AND_PARTIAL_REPAIR'}
    s={'number':55,'post_id':'L055','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],
    'problem':'尖布角與斜線靠很近，實際卻是兩個來源。','change':'原位回用完整袖面65點；中央線減弱，殘線保留。','remaining':'兩端短線、腋下尖角仍在；512差小，一倍速待驗，作者尚未驗收。','problem_remaining':'整片刪袖座會開新洞；布角尚未修，作者尚未驗收。',
    'steps':[['原位查兩種原因','尖角來自袖座；斜線追到前後片放大後的交界。'],['先鎖65點才輸出','無其他層供色的內帶；清承載層同點，另層貼父RGBA。'],['一個候選，分開去留','三底中央線減弱，兩端與尖角保留；主八向不換。']],
    'lesson':['先查供色者，再決定修哪一層。','分片前後，都要驗證重組結果。','修一段，不代表整格已通過。'],
    'evidence':[asset('whole-socket-omit.png'),asset('wholebody512.png')],'problem_evidence_caption':'實際省略診斷：尖角消失，但肩頸另露背景，不能直接採用。',
    'cover_evidence':asset('sleeve-band4x-teal.png'),'cover_caption':'實際原位對照：右版只回用65點完整袖面，兩端殘線與尖角原樣保留。','cover_kind':'真實局部候選／作者尚未驗收',
    'pair_evidence':[asset('split-first.png'),asset('complete-parent.png')],'pair_labels':['前後片各自放大再疊','同座標完整父右臂'],'comparison_caption':'同一取樣點：後片alpha100、前片153，over後193；完整來源252。這是本局部實測，不認證所有分片。',
    'flow_evidence':asset('three-phases512.png'),'flow_caption':'同鄰格只換F02；三曝光320ms診斷，作者尚未驗收。'}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[diagnostic/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','checks/source-attribution.json','checks/intervening-BODY.json','reviews/astra-art.json','checkpoints/C001/inventory.json']]+[study/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','contracts/mask-rule-v1.json','masks/coordinates.json','checks/composition.json','checks/animation-export.json','checks/viewer-browser.json','checks/replay.json','reviews/astra-art.json','reviews/astra-package.json','checkpoints/C001/inventory.json']];assert len(sources)==23
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'diagnostic_counts':read(diagnostic/'outcome.json')['counts'],'candidate_counts':c,'roles':facts['roles'],'limits':['TipSOCKETvsline splitprocess distinct','595alpha differences not595visibledefects ormask','65pixelpartialnotfullsleeve/fullS8repair','540582SOCKETalpha1known; otherendcontributionsstillpending','OwnerNOT_REVIEWED live1xUNKNOWN','0newgeneration calls, no model attribution guess'],'new_illustration_calls':0,'voice_basis':'Existing series connected story and unchanged owner hashtags','reel':'NOT_REQUESTED_USER_ONE_TXT_SIX_PNG','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST'}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assets,'new_illustration_calls':0,'concept_art':False});old=BASE.parent/'DEVLOG-20261128-R051';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode());print(json.dumps({'status':'L055_PREPARED','sources':23,'actual_asset_files':6,'new_image_calls':0}))
if __name__=='__main__':main()
