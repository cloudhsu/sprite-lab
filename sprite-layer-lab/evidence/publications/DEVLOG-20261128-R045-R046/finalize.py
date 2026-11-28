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
    meta=APP/'evidence/publications/LAYER-SERIES/posts/L050/post.json';s=read(meta);folder=APP/s['folder']
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7
    assert len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',text)
    receipt=read(BASE/'source-receipt.json');assert len(receipt['sources'])==24
    for row in receipt['sources']+receipt.get('additional_wording_amendments',[]):assert sha(ROOT/row['path'])==row['sha256']
    # Frozen parent public content is the authority, not regenerated metadata.
    baseline='964187919195d9e9f4ddaa1c44f596d3d4623545'
    names=[p.decode() for p in subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0') if p and p.lower().endswith((b'.txt',b'.png'))]
    assert len(names)==344
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(baseline+':'+p+'\n' for p in names).encode());pos=0
    for p in names:
        end=payload.index(b'\n',pos);head=payload[pos:end].split();assert head[1]==b'blob';n=int(head[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';ledgerbefore=subprocess.check_output(['git','show',baseline+':'+ledger.relative_to(ROOT).as_posix()],cwd=ROOT);assert ledgerbefore==ledger.read_bytes()
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline':baseline,'old_TXT_PNGs_byte_equal':344,'prior_post_files':343,'additional_root_TXT':1,'publication_ledger_byte_equal':True,'ledger_sha256':sha(ledger),'author_rewrites':0})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNG_dimensions':[1080,1350],'direct_sources':24,'checked':'Facts, agent roles, source values, scope, local improvement and remaining defects, native6cards/overflow, title/theme consistency, privatepath/internalround and knownsecret signatures','independent_native_visual_review':True,'new_illustration_calls':0,'external_posting':'NOT_PERFORMED','no_exhaustive_secret_detection_claim':True})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(x['post_id'][1:]) for x in series['entries'])==49
    hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [meta,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    labels=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'];s['images']=[{'file':f'{i+1:02}_{label}.png','label':label,'sha256':sha(folder/f'{i+1:02}_{label}.png')} for i,label in enumerate(labels)]
    s.update(production='COMPLETE_DRAFT',status='draft',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[],publication_evidence=None,counts={'facebook_characters':len(s['facebook']),'threads_characters':[len(t) for t in s['threads']]},rebuild_command='python tools/devlog_series.py --lab layer')
    write(meta,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});receipt.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',receipt);write(meta.parent/'sources.json',receipt)
    series['entries'].append({'post_id':'L050','path':folder.name,'metadata':meta.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(50,300,6,44);save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='# L050：來源、抽層與順序分清後，仍要看相鄰紋飾\n\n文件ID：LAYER-L050-PUBLICATION｜2026-11-28｜未發布草稿，作者未驗收。\n\n1. R045凍結44檔，八方向兩相位共16格重播用於選案，NE/F03原雙銀弧分別來自BODY舊甲與新頂層；原16格不是新失敗樣本。\n2. R046凍結75檔，唯一候選D零產圖。2418點只是明確金屬核心，混邊留BODY；B/C全RGBA與PNG位元相同，C/D247交疊點有變，其中1點alpha253→254，未量化union相同，原來源RGBA未重畫。\n3. Astra三底與512看局部支持拆層，未判D比B更自然；原NE鄰格F02/F04仍雙弧、中間D單弧，靜格設計不一致，序列替換暫緩。live1x仍UNKNOWN，不宣稱已測閃動。\n4. 綁24直接來源，以一個故事寫FB＋三Threads及六張1080×1350真實對照PNG。Codex/Astra職責及Luna未產圖寫入公稿；不是再做概念人物。\n5. Astra逐讀全文逐看六原生圖並核來源／C001，最終七檔hash後登記L050 draft。來源、相容、疊序及跨格判讀分列，使用者接受0；沒有線上發文。\n6. 統一reader50篇300圖、6發布44草稿。保留原344TXT／PNG及發布ledger原位元；搜尋、六圖、FB／三Threads複製與390寬另實測。\n7. root提交推送並讀回。METHOD0.32只採可驗證流程；下一輪先對NE各相位核原甲來源及遮擋，不把F03mask或本單格結論直接套八方向。\n\n```mermaid\nflowchart TD\nA["R045雙來源歸因／R046原值拆層"] --> B["24來源hash／單格支持、序列暫緩"]\nB --> C["FB與三Threads／六張真實對照"]\nC --> D["Astra逐看七公開檔／作者未驗收"]\nD --> E["L050草稿／保留原文與發布紀錄"]\nE --> F["同一reader搜尋、複製與手機檢查"]\n```\n'
    with (BASE/'WORKFLOW.md').open('x',encoding='utf8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';v=read(p);v['sources'].append({'method':'L050-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,v)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L050_CAP_PARTITION_SINGLE_FRAME_SUPPORTED_SEQUENCE_DESIGN_HELD_DRAFT','new_posts':1,'new_cards':6,'new_image_calls':0,'method_after':'0.32','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()},ensure_ascii=False)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
