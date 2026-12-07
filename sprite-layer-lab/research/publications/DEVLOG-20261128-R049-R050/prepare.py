"""L053: direct proxy classification, localized order repair, then full NW policy."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    local=APP/'evidence/experiments/R049';study=APP/'evidence/experiments/R050'
    for folder,expected in [(local,'5f3c3462c776b63ee148cced4838969bf446a4f1b68acdf4dc6f7b51519a74d7'),(study,'6c10ed8ae0c19d354b7b66e018dcffbd7b805531bac08d0be9aac68e0fbf4afe')]:
        p=folder/'checkpoints/C001/inventory.json';assert sha(p)==expected
        for row in read(p)['files']:assert sha(folder/row['path'])==row['sha256']
    facts=read(study/'outcome.json');counts=facts['counts'];c=read(local/'checks/composition.json');assert c['diffs']['C_D']['RGBA_changes']==13 and c['diffs']['D_E']['RGBA_changes']==19 and counts['candidate_layer_placements']==37
    trace=read(local/'prestudy/source-trace.json');assert all(v['direct_guide_front'] and v['nearest_front_Chebyshev_distance']==0 for v in trace['points'])
    series=read(APP/'devlogs/series.json');assert max(int(v['post_id'][1:]) for v in series['entries'])==52
    title='分類能重播，肩甲還是被切了';folder=APP/'devlogs'/('L053_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L053';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19);assets=[];src=Image.open(local/'previews/five-stage4x-teal.png').convert('RGBA')
    for name,columns,labels in [('socket-vs-front.png',[0,1],['只越袖座：尖角仍在','再越右臂前景：尖角消失']),('socket-only.png',[0],['只越袖座：尖角仍在']),('front-order.png',[1],['再越右臂前景：尖角消失'])]:
        out=Image.new('RGBA',(360*len(columns),440),'#007f7f');d=ImageDraw.Draw(out)
        for i,col in enumerate(columns):out.alpha_composite(src.crop((col*360,490,(col+1)*360,870)),(i*360,50));d.text((i*360+5,10),labels[i],font=font,fill='white')
        p=BASE/'assets'/name;out.save(p);assets.append({'source':(local/'previews/five-stage4x-teal.png').relative_to(ROOT).as_posix(),'source_sha256':sha(local/'previews/five-stage4x-teal.png'),'output':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'operation':'CopyactualD/E rowartpixelswithoutrescale, replaceheaderaboveartonly'})
    for name in ['shoulders-teal-F01-F04.png','shoulders-teal-F05-F08.png','wholebody512-F05-F08.png']:
        source=study/'previews'/name;dest=BASE/'assets'/name;shutil.copyfile(source,dest);assets.append({'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'output':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'Exactbytecopyactualdirectiondiagnostic'})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''上一輪西北向停在第七格：撤掉新肩甲，右臂前景分片的一個藍色尖角就切進舊甲。這次回頭查原本的3D分類，才確定那三個位置本來就被簡模直接判在前面。

它們沒有用到近鄰延伸，也不是分片程式沒照資料跑。簡模在那些點看到右上臂位於右肩甲之前；但生成的人物衣甲形狀，未必和簡模表面對得上。能重播分類，還不足以保證最後疊出來的畫面合理。

Codex追完整右臂、整層位移和深度資料，Astra沿原會話獨立核來源與實際畫面。本輪沒有請Luna產新圖，而是保留完整臂與劍的位置，只調整一小片已能辨認的舊甲銀面。

先把身體原圖裡856點銀面原值移到獨立層，暗框和混色邊仍留在身體。立刻放回原層位後，整張圖必須逐像素還原，才能繼續改疊序。

接著把兩個可能影響分開：只跨過袖座，實際改了13點，藍色尖角仍在；再先疊右臂前景片、後疊銀面核心，另外19點改變，尖角才消失。Astra看三種底色，未辨出新增切袖或浮甲；肩頂原來的短紫邊仍在，全身縮到512時差異也很小。

局部有改善，再另立西北向完整八格對照。每格沿用自己的舊甲，只讓第七格保留剛驗過的例外，其餘存留圖層維持原序。沒有把同一張遮罩複製八份，也沒有要求每格固定幾層。

完整候選各格用了4到6層，共37次貼放。三底的七個不同姿勢都能辨認出同款較窄灰甲，回收時的藍色尖角沒有回來，前後格也沒有又換回亮銀新甲。原有紫邊和部分階梯墨線仍保留。

八次曝光仍是原745毫秒，最後一格回用第一格。動畫檔逐格解碼與網頁軟體格序已核對，一倍速實看感受還待確認；原手腳、握持等問題也沒有一起算成通過，我還沒驗收人物圖。

這次留下的是一個完整西北向肩甲候選，以及從分片來源、原位還原到逐相位例外的對照。接下來會把已驗的東北、西北政策與其他方向整合，再按各自的來源與遮擋檢查。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n西北第七格的藍色切角，三個位置本來就被簡模直接判為前景，沒有用近鄰延伸。Codex追分類與原圖，Astra獨立看來源；本輪Luna未產新圖。簡模能重播，人物衣甲仍可能疊得不合適。',
    '2/3 保留完整臂和劍的位置，把856點原甲銀面原值抽層，原位放回先精確還原。跨袖座改13點，尖角仍在；再讓核心覆住右臂前景片，另19點改變，尖角才消失。三底未見新切袖，原紫邊仍在。',
    '3/3 再測完整西北向：每格自己的舊甲，只第七格沿已驗疊序，使用4到6層。八曝光、七張不同畫面，原745ms保留。靜格甲形與接合有支持，一倍速觀感待實看，我還沒驗收；接著才做八向條件整合。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_LOCAL_ORDER_AND_COMPLETE_NW_DIAGNOSTIC'}
    s={'number':53,'post_id':'L053','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'簡模直接判在前，人物銀面卻被切進一角。','change':'先精確還原，再分層查遮擋，最後跑完整方向。','remaining':'原紫邊與手腳問題保留；一倍速觀感待目視，作者尚未驗收。','problem_remaining':'分類路徑可重播，不等於生成衣甲深度已知。','steps':[['先查直接分類','三點是簡模表面分類，未用近鄰延伸。'],['原位抽層再逐層跨','跨袖座13點仍有尖角，再跨右臂前景19點才消失。'],['另立完整方向政策','各格自己的舊甲，只有第七格用已驗例外。']],'lesson':['重播分類，仍要看最終畫面。','把跨過的遮擋層分開比較。','局部通過，再逐相位驗整段。'],'evidence':[asset('socket-vs-front.png')],'problem_evidence_caption':'真實局部對照：左邊只跨袖座，右邊再跨右臂前景。原值與座標保留，僅改核心疊序。','cover_evidence':asset('shoulders-teal-F05-F08.png'),'cover_caption':'西北F05–F08實際對照：上排原新甲，下排舊甲政策；第七格保留獨立疊序。','cover_kind':'真實完整方向候選／作者尚未驗收','pair_evidence':[asset('socket-only.png'),asset('front-order.png')],'pair_labels':['只跨袖座：尖角仍在','再跨右臂前景：尖角消失'],'comparison_caption':'兩步分開歸因：實改13點、19點。三底支持局部去尖角，真實衣甲深度仍未知。','flow_evidence':asset('wholebody512-F05-F08.png'),'flow_caption':'完整NW後四曝光，原畫布縮覽512與固定地面線；不是原掌足或接地已接受。','result_rows':[['局部對照','原位還原一致；分開查兩種跨序。'],['完整方向','八曝光、七內容；4到6層、37貼放。'],['播放檢查','原745ms；解碼與軟體格序已核。'],['品質／接受','原紫邊保留，作者尚未驗收。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[local/n for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','prestudy/source-trace.json','checks/direct-depth-part-ids.json','checks/composition.json','reviews/astra-art.json','checkpoints/C001/inventory.json']]+[study/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','checks/composition.json','checks/animation-export.json','checks/viewer-browser.json','checks/replay.json','reviews/astra-art.json','reviews/astra-package.json','checkpoints/C001/inventory.json']]
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'local_counts':read(local/'outcome.json')['counts'],'direction_counts':counts,'roles':facts['roles'],'limits':['3pointdirectproxyclassification doesnotprovephysicalgeneratedclothdepth','LocalE reusedinsideonedirectioncandidate, notindependentnewF07','Fourto6layers isthisNWresult, notfixedcountorcostoptimum','0newgeneration, no money/time/successrate inference','Orderedstills +softwaretiming notlive1x artacceptance','OwnerNOT_REVIEWED explicit'],'voice_basis':'Existingseries connecteddevelopmentstory andunchangedownerhashtags','new_illustration_calls':0,'reel':'NOT_REQUESTED_USER_ONE_TXT_SIX_PNG','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST'}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assets,'new_illustration_calls':0,'concept_art':False})
    old=BASE.parent/'DEVLOG-20261128-R048';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L053_PREPARED','sources':len(sources),'image_calls':0}))

if __name__=='__main__':main()
