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
    meta=APP/'evidence/publications/LAYER-SERIES/posts/L051/post.json';s=read(meta);folder=APP/s['folder']
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7
    assert len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',text)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==24
    for row in receipt['sources']+receipt.get('additional_wording_amendments',[]):assert sha(ROOT/row['path'])==row['sha256']
    # Frozen parent public content is the authority, not regenerated metadata.
    baseline='04c84ee8335db2716ebb23c68cd85e4855b0ab3f'
    names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))]
    assert len(names)==351
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);head=payload[pos:end].split();assert head[1]==b'blob';n=int(head[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';ledgerbefore=subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT);assert ledgerbefore==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':351,'prior_post_files':350,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':24,'checked':'Facts, agent roles, source values, scope, local improvement and remaining defects, native6cards/overflow, title/theme consistency, privatepath/internalround and knownsecret signatures','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(x['post_id'][1:]) for x in series['entries'])==50
    hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [meta,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(meta,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(meta.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L051','path':folder.name,'metadata':meta.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(51,306,6,45);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='# L051：完整方向的逐相位來源政策\n\n文件ID：LAYER-L051-PUBLICATION｜2026-11-28｜未發布草稿，作者未驗收。\n\n1. R047凍結124檔，85來源釘hash；NE完整8曝光、7獨特影像，各相位只撤自己的冗餘新甲，原其他5層／座標／順序保留，不複製F03mask或套其他方向。\n2. 對照／候選16PNG與4APNG從來源byte重播，原64PNG逐byte不變。每組碼流745ms，F08copyF01；跨週期同姿勢配置180ms不另修改。viewer24圖解碼，一次軟體761.1ms完整0..7..0；不是GPU錄影或主觀1倍速測試。\n3. 原Astra逐相位三底／512看圖，支持NE單圈甲緣家族與可見接合，R046中格孤立紋飾變化消除。共同紫點／紫邊／折痕、掌足／完整部件未知保留，正式接受0。\n4. 綁24直接來源，FB＋三Threads與六張1080×1350真實對照PNG，與文章同層。明說Luna本輪未產圖，五層不是跨方向通用規則，來源RGBA不改也不表示最後alpha不變。\n5. Astra逐讀全文逐看六原生圖並核來源／C001，最終七檔hash後登記L051 draft。沒有線上發文，01–06既有雙平台發布照舊。\n6. 統一reader51篇306圖、6發布45草稿。原351份TXT／PNG及發布ledger原byte保留，搜尋、六圖、FB／三Threads複製與390寬另外實測。\n7. root提交推送並讀回。METHOD0.33只採逐相位門檻與完整方向證據規則，其他方向需各自來源／遮擋驗證，不把NE配方當全方向替換。\n\n```mermaid\nflowchart TD\nA["R047逐相位來源／NE完整八曝光"] --> B["124檔凍結／24直接來源"]\nB --> C["FB與三Threads／六張真實對照"]\nC --> D["Astra逐看最終七檔／非作者驗收"]\nD --> E["L051草稿／原文與發布清單保留"]\nE --> F["同一reader搜尋、複製與手機檢查"]\n```\n'
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L051-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,v)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L051_NE_COMPLETE8_SOURCE_POLICY_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.33','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
