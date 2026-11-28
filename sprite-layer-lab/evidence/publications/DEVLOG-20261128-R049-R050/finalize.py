"""Register only the independently reviewed local draft; preserve 52 prior posts."""
from datetime import datetime,timezone
import json,re,shutil,subprocess,sys
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha

def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())

def main():
    local=read(APP/'evidence/experiments/R049/checks/composition.json');direction=read(APP/'evidence/experiments/R050/outcome.json')['counts']
    assert local['source_pixels_reassigned']==856 and local['diffs']['C_D']['RGBA_changes']==13 and local['diffs']['D_E']['RGBA_changes']==19
    assert (direction['candidate_layer_placements'],direction['candidate_logical_exposures'],direction['unique_PNG_contents_per_group'],direction['configured_total_ms'])==(37,8,7,745)
    mp=APP/'evidence/publications/LAYER-SERIES/posts/L053/post.json';s=read(mp);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7 and len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    txt=(folder/'發文內容.txt').read_text('utf-8-sig');assert txt==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}|前臂',txt)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==20
    for row in receipt['sources']:assert sha(ROOT/row['path'])==row['sha256']
    baseline='f7fed927d49937305f68b0363c17cc5e7ee9346d';names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))];assert len(names)==365
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';assert subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT)==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':365,'prior_post_files':364,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':20,'checked':'Exactfacts/negativefacts/roles,local13and19vsfullNWscope,native6cardreview/overflow,maxtheme,privatepaths/internalrounds/knownsecretpatterns,unrelatedprivatecontent,explicitownerstatusanddirect3Dnotnearestat3points','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','reel':'NOT_REQUESTED_USER_FIXED7FILESET','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==52
    history=BASE/'history/before-registration';history.mkdir(parents=True)
    for p in [mp,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,history/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(mp,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(mp.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L053','path':folder.name,'metadata':mp.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(53,318,6,47);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L053：直接分類追查與完整NW條件疊序

文件ID：LAYER-L053-PUBLICATION｜2026-11-28｜本機未發布草稿，作者尚未驗收。

1. R049凍結73檔，R050凍結122檔；讀回20直接來源。三切點是簡模直接右上臂在肩甲前，不是近鄰延伸。能重播簡模不證明生成衣甲真實深度。
2. 局部原值核心856點，原位重播B=C，跨socket13點仍尖，再跨front19點去尖；三底靜格支持E，原短紫邊保留。E僅一個局部候選，後續方向重用它不另算獨立生成。
3. R050另契約111來源與全部七姿勢完整存留序。各格自己舊甲、只F07沿E，4–6層、37貼放。8曝光7不同內容，原745ms/F08copyF01，4APNG32曝光解碼，實際軟體循環758.7ms；live觀感UNKNOWN，不當作者接受。
4. 一篇FB＋三Threads，六張1080×1350真實診斷文圖同層；角色公開Codex追查、Astra獨立覆核、Luna本輪無產圖。大主題依registry，明列原紫邊與作者尚未驗收。
5. 原Astra實看全文及六原生圖，以最終七檔hash核可本機draft整合。保留舊365份TXT/PNG與發布ledger；01–06雙平台發布不改，沒有外部發文。
6. 同一reader53篇318圖、6發布47草稿；搜尋、六圖、四種複製與390寬另核。R049/R050凍結文中「暫緩／擬L053」保留當時狀態，本篇記實際完成而不回寫它。

```mermaid
flowchart TD
A["R049直接分類／分開跨兩層"] --> B["R050完整NW條件政策"]
B --> C["20來源／FB與三Threads／六圖"]
C --> D["Astra逐讀六圖與七檔hash"]
D --> E["L053本機草稿／作者尚未驗收"]
E --> F["同一reader搜尋、複製、手機驗證"]
```
'''
    actual_cycle=round(read(APP/'evidence/experiments/R050/checks/viewer-browser.json')['software_cycle_ms'],1)
    md=md.replace('實際軟體循環758.7ms','實際軟體循環'+str(actual_cycle)+'ms')
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L053-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L053_DIRECT_DEPTH_CLASSIFICATION_AND_FULL_NW_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.36','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    old=BASE.parent/'DEVLOG-20261128-R048';verifier=(old/'verify-reader.mjs').read_text('utf8')
    for before,after in [(old.name,BASE.name),('L052','L053'),('52topics','53topics'),('===52','===53'),('312images','318images'),("includes('312')","includes('318')"),('data-number="52"','data-number="53"'),("['52-fb'","['53-fb'"),("['52-thread-'","['53-thread-'"),('topics:52','topics:53'),('images:312','images:318'),('drafts:46','drafts:47')]:verifier=verifier.replace(before,after)
    (BASE/'verify-reader.mjs').write_bytes(verifier.encode());print(json.dumps(result))

if __name__=='__main__':main()
