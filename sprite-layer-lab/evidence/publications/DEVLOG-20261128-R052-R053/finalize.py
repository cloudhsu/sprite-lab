"""Register reviewed L055; preserve54priorposts, allresearch andpublicationledger."""
from datetime import datetime,timezone
import re,shutil,subprocess,sys,json
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha
def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def main():
    mp=APP/'evidence/publications/LAYER-SERIES/posts/L055/post.json';s=read(mp);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())];review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7 and len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    txt=(folder/'發文內容.txt').read_text('utf-8-sig');assert txt==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n';assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',txt)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==23
    for row in receipt['sources']:assert sha(ROOT/row['path'])==row['sha256']
    for id,count,expected in [('R052',100,'7622d6754e38685ec9c89a59fec2ea55dc519850a002803d217d4c37dd594bf5'),('R053',76,'85a540b9db887ff97dd740266f6641e87662f9a1dfe5fb96e13b61edf735c853')]:
        base=APP/'evidence/experiments'/id;cp=base/'checkpoints/C001/inventory.json';assert sha(cp)==expected and len(read(cp)['files'])==count
        for row in read(cp)['files']:assert sha(base/row['path'])==row['sha256']
    baseline='0852e6c327c343c427ac0cf17578d001f5e43168';names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))];assert len(names)==379
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';assert subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT)==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':379,'prior_post_files':378,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0,'research_frozen_files_preserved':176})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':23,'checked':'Exacttwo-cause/65point/100153193252/roles andlimits; realassets; independentnative6cardreview andoverflow; largesttheme; privatepaths/internalIDs/knownsecretpatterns absent','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==54;history=BASE/'history/before-registration';history.mkdir(parents=True)
    for p in [mp,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,history/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)];s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer');write(mp,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(mp.parent/'sources.json',receipt);series['entries'].append({'post_id':'L055','path':folder.name,'metadata':mp.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(55,330,6,49);save(BASE/'checks/series-sync.json',result);assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L055：兩種原因與65點袖面部分改善

文件ID：LAYER-L055-PUBLICATION｜2026-11-28｜本機未發布草稿，作者尚未驗收。

1. R052凍結100檔：尖角袖座單獨供色，省整片會開頸孔；線點BODY透明，前後片各自LANCZOS後over可重現alpha缺口。整臂595差值不當修補mask。
2. R053凍結76檔：29輸入、先鎖65點，三承載層清同點、完整父RGBA另層正常組合。內等父外等原，原alpha248–252保留，原完整臂／手／劍及mask／配方都留。
3. 原Astra支持中央線減弱的唯一局部候選，兩端短線／尖角保留，512差小。540582袖座alpha1已知，其他殘端供色仍待查，不把靠甲／墨邊當已知來源。3格90/90/140ms共320，並非完整攻擊；live1x與完整S8未知。
4. 讀23直接來源，FB＋三Threads、六張1080×1350同層圖卡。使用真實前後片／完整父、整袖座省略、65點前後及有序靜格，資料圖說沒有新概念產圖。公開Codex／Astra／Luna角色，0本輪生成。
5. 原Astra實看全文與六原生卡並核7檔hash，允許本機draft整合。舊379份TXT/PNG與ledger逐byte保留，無外部發文。
6. 同一reader55篇330圖、6發布49草稿；搜尋、6圖、4種複製、390寬及流程卡另核。R052/R053凍結文內擬L055留當時狀態，由本publication紀錄實際完成。

```mermaid
flowchart TD
A["R052兩因／R053唯一65點候選"] --> B["23來源／部分改善與殘留界線"]
B --> C["FB與三Threads／六張真實圖卡"]
C --> D["原Astra全文六卡／七檔hash"]
D --> E["L055本機草稿／作者尚未驗收"]
E --> F["同一reader搜尋、複製、手機檢查"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L055-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L055_TWO_CAUSES_AND_65POINT_SLEEVE_PARTIAL_REPAIR_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.39','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    old=BASE.parent/'DEVLOG-20261128-R051';verifier=(old/'verify-reader.mjs').read_text('utf8')
    for before,after in [(old.name,BASE.name),('L054','L055'),('54topics','55topics'),('===54','===55'),('324images','330images'),("includes('324')","includes('330')"),('data-number="54"','data-number="55"'),("['54-fb'","['55-fb'"),("['54-thread-'","['55-thread-'"),('topics:54','topics:55'),('images:324','images:330'),('drafts:48','drafts:49')]:verifier=verifier.replace(before,after)
    (BASE/'verify-reader.mjs').write_bytes(verifier.encode());print(json.dumps(result))
if __name__=='__main__':main()
