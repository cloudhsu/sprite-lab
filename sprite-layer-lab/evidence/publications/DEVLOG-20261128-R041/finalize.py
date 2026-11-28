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
    meta=APP/'evidence/publications/LAYER-SERIES/posts/L047/post.json';s=read(meta);folder=APP/s['folder'];public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    review=read(BASE/'reviews/astra-final-review.json');assert review['draft_integration_approved'] and public==review['public_hashes'];assert len(public)==7
    assert len(list(folder.glob('*.png')))==6
    for p in folder.glob('*.png'):assert Image.open(p).size==(1080,1350)
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==s['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(s['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',text)
    facts=read(BASE/'source-receipt.json');assert len(facts['sources'])==16
    for row in facts['sources']:assert sha(ROOT/row['path'])==row['sha256']
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'native_PNGs':6,'dimensions':[1080,1350],'direct_sources':16,'literal_private_paths_internal_rounds_known_secret_signatures':0,'independent_native_visual_review':True,'thread_characters':[len(v) for v in s['threads']],'new_illustration_calls':0,'exhaustive_secret_detection_claimed':False})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(v['post_id'][1:]) for v in series['entries'])==46;hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [meta,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    s.update(status='draft',production='COMPLETE_DRAFT',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[]);write(meta,s);write(BASE/'stories.json',{'id':BASE.name,'series_theme':s['series_theme'],'stories':[s]});facts.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',facts);write(meta.parent/'sources.json',facts)
    series['entries'].append({'post_id':'L047','path':folder.name,'metadata':meta.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert (result['topics'],result['images'],result['published'],result['drafts'])==(47,282,6,41);save(BASE/'checks/series-sync.json',result);assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    md='''# L047：先查新舊來源，再挑下一個介入

文件ID：LAYER-L047-PUBLICATION｜2026-11-28｜未發布草稿；作者尚未接受。

1. R041已凍結79檔。新發現是同預定舉劍姿勢的舊來源中點25.660px、現行14.183px；同鄰格下中格由最寬變最窄。這補上R040跨格比較無法定位來源歷史的不足，不是新的生成成功率。
2. 鎖16份直接來源，包含兩份完整父來源、原映射、獨立舊點位、完整搜尋範圍、原核心8控制、兩路各1458參數設定、B729凍結回歸、重播、去留與C001。alpha包含墨線與AA，歷史生成上下文混雜，不孤立歸因拆層。
3. 寫FB與三Threads，最大系列主題和作者hashtags沿用；六張1080×1350PNG用真實完整部件、人物成圖及截線。兩個版本採相同160×290原生窗、最近鄰3倍顯示，無bboxfit或重新置中。
4. Astra讀全文、逐看六卡並核16來源，准草稿整合；建議把動畫錯覺措辭改為本輪直接觀測的靜態來源。保存原TXT、stories和初審收據後，精確改一句，三Threads與六卡不變。
5. Astra讀回最終TXT與六卡hash，最終七檔鎖於review。不將「比較接近網格」寫成美術合格；清楚說下一輪整刃候選尚未產生，且外緣與材質共同變更不能拆開歸功。
6. 登錄原series及唯一reader，保留01–06 FB/Threads發布。搜尋、六圖、FB＋三Threads複製與390寬畫面用實際瀏覽器核查；舊46篇322文圖、額外根TXT及25輪凍結索引另核保留。
7. root整合、提交推送並讀回遠端內容。METHOD0.29未改；本輪新增診斷證據，下一個實作先驗舊刃清除後的原背景／白髮，再獨立預審一次完整可見刀刃候選。

```mermaid
flowchart TD
A["R04179檔凍結／新舊來源差異"] --> B["16來源hash／FB＋三Threads"]
B --> C["六張真實同窗對照"]
C --> D["Astra逐看；精確靜態觀測措辭"]
D --> E["L047草稿／原reader"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf-8') as f:f.write(md)
    p=APP/'evidence/workflows/report-sources.json';r=read(p);r['sources'].append({'method':'L047-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,r)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    e={'event_id':'EV-082','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L047_HISTORICAL_SOURCE_DIAGNOSIS_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'image_calls':0,'method_after':'0.29','owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()};p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-082' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as f:f.write(json.dumps(e,ensure_ascii=False)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
