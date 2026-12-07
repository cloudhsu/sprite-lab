"""Register the independently reviewed local draft; never publish or rewrite old copy."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())

def main():
    meta=APP/'evidence/publications/LAYER-SERIES/posts/L049/post.json';s=read(meta);folder=APP/s['folder']
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7
    assert len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',text)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==20
    for row in receipt['sources']+receipt.get('additional_wording_amendments',[]):assert sha(ROOT/row['path'])==row['sha256']
    # Frozen parent public content is the authority, not regenerated metadata.
    baseline='d7f56eb283aee68f69e678c93c502847c8f0b505'
    names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))]
    assert len(names)==337
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);head=payload[pos:end].split();assert head[1]==b'blob';n=int(head[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';ledgerbefore=subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT);assert ledgerbefore==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':337,'prior_post_files':336,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':20,'checked':'Facts, agent roles, source values, scope, local improvement and remaining defects, native6cards/overflow, title/theme consistency, privatepath/internalround and knownsecret signatures','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(x['post_id'][1:]) for x in series['entries'])==48
    hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [meta,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(meta,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(meta.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L049','path':folder.name,'metadata':meta.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(49,294,6,43);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L049：來源歸層與99點RGB局部改善

文件ID：LAYER-L049-PUBLICATION｜2026-11-28｜未發布草稿；使用者未接受。

1. 來源：R044凍結117檔；20份直接sourcehash及AM001措辭更正包括來源歸層、mask與供色表、程式與Astra檢查、兩配方與短序列。單一SE/F03、一個零生成RGB候選，沒有新模型來源。
2. 主題：原先猜肩甲低alpha邊，移開頂層才確認主要來自袖座且含高alpha。文章講判因如何改變修補對象，不宣稱去背成因已確定或通用自動清紫。
3. 文圖：一份FB＋三段Threads TXT、六張1080×1350真實來源對照PNG，與文章同層。Codex與Astra職責、未呼叫Luna、99點一次修改與0alpha差、殘色和平色、512差異小、live閃色未接受均寫入公稿。
4. Astra逐讀全文、逐看六原生圖並核20來源、AM001與C001；最終七檔hash核可。root再查事實、版面與已知敏感格式，保留使用者接受UNKNOWN；AI不是發布授權。
5. 沿現有最大篇號續L049，統一reader變49篇294圖、6發布43草稿。舊337份TXT／PNG及發布ledger逐位元相同；沒有線上貼文動作。搜尋、六圖、四份複製與390寬另實測。
6. root整合提交推送並讀回；本輪方法只採來源歸層與RGB／alpha分驗。短序列與八方向／掌足／完整部件等未決事項分開記。

```mermaid
flowchart TD
A["R044來源歸層與局部改善凍結"] --> B["20來源hash／FB與三Threads"]
B --> C["六張實際對照PNG／無新增產圖"]
C --> D["Astra獨立核稿核圖／七檔hash"]
D --> E["L049草稿／原文與發布記錄不改"]
E --> F["同一reader搜尋複製與手機檢查"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L049-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,v)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L049_SOURCE_LAYER_ATTRIBUTION_RGB_REPAIR_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.31','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
