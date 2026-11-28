"""L051: one complete direction policy after per-phase source verification."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    study=APP/'evidence/experiments/R047';facts=read(study/'outcome.json');counts=facts['counts'];browser=read(study/'checks/viewer-browser.json');cycle=round(browser['software_cycle_ms']);assert cycle==761
    assert sha(study/'checkpoints/C001/inventory.json')=='79fdeaa104028880889e9a6bb9cd324f56e4a974254532083137278eb62fbf45'
    assert counts['image_tool_calls']==0 and counts['candidate_logical_exposures']==8 and counts['candidate_unique_frame_contents']==7
    series=read(APP/'devlogs/series.json');assert max(int(x['post_id'][1:]) for x in series['entries'])==50
    title='同一個方向，八格都要核對來源';folder=APP/'devlogs'/('L051_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L051';meta.mkdir()
    for name in ['assets','checks','reviews']:(BASE/name).mkdir()
    rows=[]
    for src in [study/'previews/shoulders-teal-F01-F04.png',study/'previews/shoulders-teal-F05-F08.png',study/'previews/wholebody-512-F01-F04.png']:
        dest=BASE/'assets'/src.name;shutil.copyfile(src,dest);rows.append({'source':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'copy_only':True})
    src=study/'prestudy/NE-original-BODY-top-F01-F04-3x.png';dest=BASE/'assets/F03-original-BODY-newtop-row.png';Image.open(src).crop((0,840,1200,1260)).save(dest);rows.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'output_sha256':sha(dest),'diagnostic_crop':[0,840,1200,1260],'no_art_source_edit':True})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18);index=read(study/'inputs/source-index.json')
    for group in ['CONTROL','SINGLE-SOURCE']:
        board=Image.new('RGBA',(520,1160),'#007f7f');draw=ImageDraw.Draw(board)
        for i,f in enumerate(index['frames']):
            src=study/'composites'/group/(f['id']+'.png');im=Image.open(src).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);x=(i%2)*260;y=(i//2)*290;board.alpha_composite(bg.crop(tuple(f['display_native_window'])).resize((260,260),Image.Resampling.NEAREST),(x,y+30));draw.text((x+6,y+5),f['id']+' '+str(f['duration_ms'])+'ms',font=font,fill='white')
        dest=BASE/'assets'/(group+'-all8-shoulders.png');board.save(dest);rows.append({'copy':dest.relative_to(ROOT).as_posix(),'output_sha256':sha(dest),'source':'All8 '+group+' images andperphaseexplicitnativewindows in R047inputs/source-index.json','layout':'2columns4rows, fixed2x nativeview; diagnosticonly, no sprite recentering'})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''上一輪只改舉劍過頭那一格，少了一圈多疊的銀邊；放回前後格，肩甲紋飾反而不一致。這次把東北向完整八格放在一起，先核對每個姿勢的來源，再試同一套來源政策。

沒有把中間格的遮罩複製八份。先逐格看BODY保留的舊甲、新甲頂層，以及持劍袖根怎麼接回身體。主斬和隨揮時，肩甲只露出窄面，也先查接合，沒有因為露得少就補寬。

Codex負責釘來源雜湊、重組和檢查，Astra逐相位獨立看圖。這輪沒有請Luna產新圖。確認七個不同姿勢都有可用的原肩甲後，才輸出一個東北向候選：每格各自撤掉冗餘新甲，其他五層的原像素、位置與順序保留。

結果在三種底色的近圖與512全身圖裡，七個姿勢都沿用單圈甲緣。抬肘、舉劍、前踏之間，已沒有中間格獨自少一圈、下一格又冒回來的落差。窄甲下緣仍接著袖布，回收後甲面重新變寬；Astra未辨出撤層新增的浮甲、切布或露底縫。

這裡的五層是這個方向的條件結果。原BODY剛好保有可用肩甲，才不需要再疊一片新甲；其他方向可能已清掉舊甲，或被髮頸遮住，不能照單全刪。

程式另外逐格確認：原版能精確重播，候選等於原配方的前五層，差異只出現在各自被撤頂層的範圍。原來源RGBA沒有編輯，但最後少疊一層，合成圖的alpha仍會變，兩件事分開記錄。

動畫保留原來的快慢節奏，共745毫秒。八次曝光只有七張不同畫面，最後一格沿用第一格。跨週期時，末格和下一輪首格同姿勢共180毫秒，這是原時間安排，沒有重新置中或另改停頓。

原生與512動畫檔都能逐格解碼還原；一次瀏覽器軟體紀錄約761毫秒，格序確實跑完一圈。這是檔案和播放器檢查，仍不能替代實看一倍速的動作感受，也不是我已經驗收。

舊甲內的小紫點、袖邊毛色和上臂淡折線還在。這次只改善來源與跨格甲紋一致性，沒有把原本的手腳、材質和接地問題一起算成通過。

東北向完整候選先留下，原有64格不替換。下一步會按其他方向自己的來源和遮擋去判斷，先確認哪片甲真的需要，再決定留下、分開或合併哪些圖層。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n上一輪只改中格，肩甲內圈消失又出現；這次逐相位核對整個東北向。Codex做來源與重組、Astra獨立看圖，Luna本輪沒有產新圖。只撤各格冗餘新甲，其他原層和座標保留。',
    '2/3 三底近圖與512全身裡，七個不同姿勢都維持單圈甲緣，未辨出新增袖根缺口。八曝光、七張不同圖，末格沿用首格；原配置745ms保留。這個方向可用原BODY甲，不代表其他方向也該刪頂層或固定五層。',
    '3/3 動畫檔逐格解碼一致，一次瀏覽器軟體紀錄約761ms，但一倍速觀感仍待目視，我還沒驗收。原紫點、毛邊及手腳問題也沒宣稱解決。保留完整NE候選和來源證據，原64格照舊；下一步按其他方向各自的來源與遮擋再判。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_ALL_PHASE_SOURCE_POLICY_DIAGNOSTIC'}
    s={'number':51,'post_id':'L051','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'只改一格後紋飾不一致，完整方向怎麼處理？','change':'逐相位核來源，再比較一個方向的來源政策。','remaining':'原紫點與毛邊仍在；一倍速觀感待目視，作者尚未驗收。','problem_remaining':'五層是NE本輪結果，不是全方向固定配方。','steps':[['每個姿勢先看原層','核舊甲、袖根與遮擋，不複製F03遮罩。'],['一方向、同一來源政策','各格只撤冗餘頂層，其餘原byte與座標保留。'],['完整八格再驗','原時間、首尾回用、三底靜格與播放紀錄分列。']],'lesson':['來源政策要核每個動作相位。','露得少，先查遮擋與接合。','曝光、不同圖與呼叫次數分開記。'],'evidence':[asset('F03-original-BODY-newtop-row.png')],'problem_evidence_caption':'實際原層：完整合成、BODY舊甲、新頂層。其他相位也各自核對，不只看這一格。','cover_evidence':asset('shoulders-teal-F01-F04.png'),'cover_caption':'真實F01–F04：上排原雙來源，下排單來源；後四格與首尾也納入覆核。','cover_kind':'真實完整方向對照／候選未驗收','pair_evidence':[asset('CONTROL-all8-shoulders.png'),asset('SINGLE-SOURCE-all8-shoulders.png')],'pair_labels':['原版八曝光／雙來源','候選八曝光／單來源'],'comparison_caption':'各相位自己的原生肩部窗；實際sprite未重新置中。F08沿用F01，七張不同內容。','flow_evidence':asset('wholebody-512-F01-F04.png'),'flow_caption':'相同原畫布縮覽512；橘線只顯示固定錨點，不畫進sprite，也不認證原接地正確。','result_rows':[['政策範圍','NE八曝光／七張不同內容。'],['來源檢查','八格前五層重播；支撐外差0。'],['時間記錄','745ms配置；一次軟體約761ms。'],['品質／接受','甲緣與接合有支持；作者未驗收。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[study/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','inputs/source-index.json','reviews/astra-preflight.json','reviews/astra-art.json','checks/composition.json','checks/raster-reads.json','checks/animation-export.json','checks/viewer-browser.json','checks/replay.json','checks/sequence-stage-manifest.json','sequences/CONTROL.json','sequences/SINGLE-SOURCE.json','checkpoints/C001/inventory.json','composites/SINGLE-SOURCE/F01.json','composites/SINGLE-SOURCE/F03.json','composites/SINGLE-SOURCE/F05.json','composites/SINGLE-SOURCE/F08.json']]+[APP/'evidence/experiments/R046'/n for n in ['outcome.json','reviews/astra-art.json','checkpoints/C001/inventory.json']]
    assert len(sources)==24
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'observed':counts,'software_cycle_observation_ms':browser['software_cycle_ms'],'causal_limits':['OneNE policycandidate,not7generationindependentsamples','Single-source not universal5layerbest orwholeimagegenerator superiority','Surviving sourceRGBA preserved,finalalpha changes fromsourceomission','745ms is configured/APNG total; one softwarecallback observation761.1ms, not average orGPUvideo','AI reviewed orderedstills, live1x subjectivequalityUNKNOWN','Originalpurple/hand/foot/hiddenaxis limits remain; no owneracceptance'],'roles':facts['roles'],'voice_basis':'Designated series structure and unchanged ownerhashtags','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST','new_illustration_calls':0}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':rows,'new_illustration_calls':0,'concept_art':False})
    old=BASE.parent/'DEVLOG-20261128-R045-R046';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L051_PREPARED','sources':24,'new_image_calls':0}))

if __name__=='__main__':main()
