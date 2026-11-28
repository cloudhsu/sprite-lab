"""Register independently reviewed L054; preserve all53 existing posts."""
from datetime import datetime,timezone
import re,shutil,subprocess,sys
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha
import json
def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def main():
    mp=APP/'evidence/publications/LAYER-SERIES/posts/L054/post.json';s=read(mp);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7 and len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    txt=(folder/'發文內容.txt').read_text('utf-8-sig');assert txt==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n';assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',txt)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==17
    for row in receipt['sources']:assert sha(ROOT/row['path'])==row['sha256']
    cp=APP/'evidence/experiments/R051/checkpoints/C001/inventory.json';assert sha(cp)=='f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800'
    for row in read(cp)['files']:assert sha(cp.parents[2]/row['path'])==row['sha256']
    baseline='849f35a0588ca96ae2d9585c63e58909baed4f03';names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))];assert len(names)==372
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';assert subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT)==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':372,'prior_post_files':371,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0,'R051_frozen_files_preserved':760})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':17,'checked':'Exact source selection, counts and limits; real asset captions; explicit NOT_REVIEWED; native6card independent review/overflow; largest theme; private paths/internal round IDs/known secret patterns absent','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==53
    history=BASE/'history/before-registration';history.mkdir(parents=True)
    for p in [mp,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,history/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(mp,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(mp.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L054','path':folder.name,'metadata':mp.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(54,324,6,48);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L054：整包覆蓋與分項美術證據

文件ID：LAYER-L054-PUBLICATION｜2026-11-28｜本機未發布草稿，作者尚未驗收。

1. 讀R051凍結760檔及17直接來源；兩向沿既有肩甲政策，六向保留原圖。128張重播、8圖集、32APNG是包裝覆蓋，沒有新產圖或美術格候選。
2. Astra實看56不同姿勢，336欄分項；19明標D欄跨17方向格，加入F08回用跨20曝光。這不是缺陷總數、生成失敗率或作者拒絕率。手別／左右靴／承重未認證。
3. 文章把S/F02可見布角和N/F05主斬辨讀列為尚未修的實測觀察；供色歸因與遮罩試驗是下一輪。地面線當格權威與一次／診斷循環分開，軟體收據不當主觀一倍速接受。
4. 一份FB＋三Threads，六張1080×1350 PNG與TXT同層，來源／裁圖／Astra審查在evidence。配圖為實際整合與局部雙背景，說明圖依結果製作；無新概念產圖。
5. 原Astra逐讀六張原生卡與全文後核最終七檔hash，允許本機draft整合。舊372份TXT/PNG與發布ledger逐byte保留，沒有外部發文。
6. 同一reader54篇324圖、6發布48草稿；搜尋、圖像解碼、四種複製、390寬與流程卡另核。R051凍結文中擬L054保留當時狀態，這份記錄補實際完成。

```mermaid
flowchart TD
A["R051凍結／17直接來源"] --> B["來源政策與56姿勢分項結果"]
B --> C["FB與三Threads／六張真實證據圖卡"]
C --> D["原Astra全文及六卡／七檔hash"]
D --> E["L054本機草稿／作者尚未驗收"]
E --> F["同一reader搜尋、複製、手機檢查"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L054-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L054_EIGHT_DIRECTION_COVERAGE_VS_ART_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.37','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    old=BASE.parent/'DEVLOG-20261128-R049-R050';verifier=(old/'verify-reader.mjs').read_text('utf8')
    for before,after in [(old.name,BASE.name),('L053','L054'),('53topics','54topics'),('===53','===54'),('318images','324images'),("includes('318')","includes('324')"),('data-number="53"','data-number="54"'),("['53-fb'","['54-fb'"),("['53-thread-'","['54-thread-'"),('topics:53','topics:54'),('images:318','images:324'),('drafts:47','drafts:48')]:verifier=verifier.replace(before,after)
    (BASE/'verify-reader.mjs').write_bytes(verifier.encode());print(json.dumps(result))
if __name__=='__main__':main()
