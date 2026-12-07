"""Register the exact independent-review draft and retain published authority."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,shutil,sys
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def write(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def main():
    meta=APP/'evidence/publications/LAYER-SERIES/posts/L048/post.json';s=read(meta);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7
    assert len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',text)
    facts=read(BASE/'source-receipt.json');assert len(facts['sources'])==23
    for row in facts['sources']:assert sha(ROOT/row['path'])==row['sha256']
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'native_PNGs':6,'dimensions':[1080,1350],'direct_sources':23,'literal_private_paths_internal_rounds_known_secret_signatures':0,'independent_native_visual_review':True,'thread_characters':[len(v) for v in s['threads']],'new_illustration_calls':0,'exhaustive_secret_detection_claimed':False})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==47;hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [meta,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    s.update(status='draft',production='COMPLETE_DRAFT',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[]);write(meta,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});facts.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',facts);write(meta.parent/'sources.json',facts)
    series['entries'].append({'post_id':'L048','path':folder.name,'metadata':meta.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(48,288,6,42);save(BASE/'checks/series-sync.json',result);assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='# L048：完整刀刃先驗，清底與來源分開記\n\n文件ID：LAYER-L048-PUBLICATION｜2026-11-28｜未發布草稿；使用者未接受。\n\n1. R042凍結160檔，含139全套／8直接控制、v1原生漏檢在0call修正、清底／原刃回放差0，以及一次透明blade來源退回。刀尖偏2px、根偏82px，沒有裁短貼回。\n2. 綁23份直接來源hash，包含原層配方證據、兩版預審、唯一artifact與呼叫、raw完整來源、原生範圍、整層位移不可能同時對齊兩端的條件推導、C001與去留。不是23個獨立樣本。\n3. FB與三Threads沿用最大系列主題及作者hashtags。六張1080×1350PNG用原清底、原刃回放、同115×325原生窗3倍之原人物及完整新blade；新blade未合成，沒有為配圖另產角色。\n4. Astra讀全文、逐看六原生PNG並核來源；最終稿明說2630是同一圖的數值非缺陷數、139全套8直接、原3px混色帶未知、0新合成/動畫/作者接受，以及新ref4guide尚未做。修訂若有，初稿與原PNG留history。\n5. 最終七檔按獨立審查hash登錄draft，保留發布清單空白。統一reader48篇288圖、6已發布42草稿；原01–06雙平台發布不變。\n6. 實際核查搜尋、六圖、FB及三Threads複製、390寬無溢出。舊47篇329文圖與額外根TXT、R017–R042共26輪凍結索引另核保留，原R008–R016用既有repo審計。\n7. root整合提交推送並讀回遠端。METHOD0.30只採原層還原與原生完整性守衛，來源未套用；新單刃guide參照的下一輪仍須獨立預審，不因本文而宣稱生成成功。\n\n```mermaid\nflowchart TD\nA["R042原層清底／原刃回放0"] --> B["原生漏檢先修／一次長刃退回"]\nB --> C["23來源hash，FB＋三Threads＋六真圖"]\nC --> D["Astra逐看／最終七檔核可"]\nD --> E["L048草稿，原reader與發布紀錄保留"]\n```\n'
    with (BASE/'WORKFLOW.md').open('x',encoding='utf-8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';r=read(p);r['sources'].append({'method':'L048-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,r)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    e={'event_id':'EV-084','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L048_FULL_SOURCE_BEFORE_OCCLUSION_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'image_calls':1,'method_after':'0.30','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()};p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-084' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as f:f.write(json.dumps(e,ensure_ascii=False)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
