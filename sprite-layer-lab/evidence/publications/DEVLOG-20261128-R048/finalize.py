"""Integrate reviewed L052 into the same reader, retaining old author bytes."""
from datetime import datetime,timezone
import json,re,shutil,subprocess,sys
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha

def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())

def main():
    mp=APP/'evidence/publications/LAYER-SERIES/posts/L052/post.json';s=read(mp);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7 and len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    txt=(folder/'發文內容.txt').read_text('utf-8-sig');assert txt==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}|前臂',txt)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==18
    for row in receipt['sources']:assert sha(ROOT/row['path'])==row['sha256']
    baseline='7b2986a13850eba297eec99e0e2cb774ca4852a2';names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))];assert len(names)==358
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';assert subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT)==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':358,'prior_post_files':357,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':18,'checked':'Fact andnegativeclaims,actualroles,sourcevalue/scope,6nativecards/overflow,seriesmaximumtheme,privatepaths/internalrounds/knownsecretpatterns,unrelatedprivatecontent andanatomicalforearm wording','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','reel':'NOT_REQUESTED_USER_FIXED_7FILESET','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==51
    hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [mp,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(mp,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(mp.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L052','path':folder.name,'metadata':mp.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(52,312,6,46);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L052：來源存在仍要檢查完整疊序

文件ID：LAYER-L052-PUBLICATION｜2026-11-28｜本機草稿，作者尚未驗收，未對外發布。

1. 從R048凍結232檔讀回18份直接來源；16代表控制、12撤層、4NA及F07追加失敗一對共30PNG，原64格逐byte未變。模型呼叫0，無NW完整候選。
2. 故事聚焦：NW七姿勢BODY有甲，F07存留RIGHT-front卻切入甲面；N同方向兩相位不同、E/SE主斬警示0失甲作相關反例。三點只歸因來源，布三維前後未知。
3. 文章與三Threads沿現有系列語氣，公開說Codex重播、Astra看圖，Luna未產新圖；六張1080×1350配圖採實際診斷原像素顯示，重新標頭放在圖外。
4. 原Astra讀全文及六圖，以最終七檔hash准本機草稿整合；不代替作者或發布。依既有最大篇號51新增52，文圖同層，metadata在evidence。
5. 保留358份舊TXT/PNG與發布ledger原bytes。統一reader52篇312圖、6篇雙平台已發布、46草稿；來源、審查、重建與health收據齊全。
6. root核搜尋、六圖解碼、四種複製和390寬；完成適當驗證後commit/push並讀回。R048凍結的「擬整理L052」保留當時狀態，本文追加實際完成結果，不回寫它。

```mermaid
flowchart TD
A["R048預審失敗／18直接來源"] --> B["單一故事：完整存留疊序"]
B --> C["FB與三Threads／六張真實對照"]
C --> D["Astra實看七檔／作者尚未驗收"]
D --> E["L052草稿／舊文與發布清單保留"]
E --> F["同一reader／搜尋複製與手機驗證"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L052-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L052_FULL_SOURCE_ORDER_FAILED_PREFLIGHT_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.34','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    old=BASE.parent/'DEVLOG-20261128-R047';verifier=(old/'verify-reader.mjs').read_text('utf8')
    for before,after in [(old.name,BASE.name),('L051','L052'),('51topics','52topics'),('===51','===52'),('306images','312images'),("includes('306')","includes('312')"),('data-number="51"','data-number="52"'),("['51-fb'","['52-fb'"),("['51-thread-'","['52-thread-'"),('topics:51','topics:52'),('images:306','images:312'),('drafts:45','drafts:46')]:verifier=verifier.replace(before,after)
    (BASE/'verify-reader.mjs').write_bytes(verifier.encode());print(json.dumps(result))

if __name__=='__main__':main()
