"""Register only the exact seven artifacts reviewed by existing Astra."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,shutil,sys
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,v):
    with path.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def write(path,v):path.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def main():
    metadata=APP/'evidence/publications/LAYER-SERIES/posts/L046/post.json';story=read(metadata);folder=APP/story['folder'];pngs=sorted(folder.glob('*.png'))
    expected=['c82de69fa8c651274af26ba682b8cc3895f13663ceb1de4248952cc9c6a862b5','ae39588faae0cb26d421bfe316323dff2a4ee3971d5b2aaec01d47ffeb260a7c','fff953bddec913c77522f6f2bb2d89659c874cd97cc4c4d6248ff0d119a691ef','0b7587229b278a2af89e16a6030f0821de0398da4bb97ae49f20f3b88aa668f5','040c6eadf4d1aff11aa6b333530464eb39fe0120c0183f06b8d0a2acffa9cab0','b2b52849ee39c3706ccce4ae64d5a0775548267436556ddd5567b04dfa7fc3a8']
    assert [sha(p) for p in pngs]==expected
    assert sha(folder/'發文內容.txt')=='5e912ca344ab48c5f22468aa71cfe5b72ce818421cf3c50423ca20c7ced093b8'
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())];assert len(public)==7
    for p in pngs:assert Image.open(p).size==(1080,1350)
    txt=(folder/'發文內容.txt').read_text('utf-8-sig');assert txt==story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    assert not re.search(r'[A-Z]:[\\/]|127\.0\.0\.1|R0\d{2}|ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}',txt)
    facts=read(BASE/'source-receipt.json');assert len(facts['sources'])==15
    for r in facts['sources']:assert sha(ROOT/r['path'])==r['sha256']
    save(BASE/'reviews/astra-final-review.json',{'source':'Actual existing /root/astra_art_review final response; root transcription','draft_integration_approved':True,'six_native_PNGs_reviewed_initially':True,'revised_TXT_cards4_5_rechecked':True,'other_four_cards_hash_equal':True,'direct_sources_verified':15,'public_hashes':public,'decision':'Integrate unpublished draft only; no owner acceptance or external posting.'})
    save(BASE/'checks/content-health.json',{'status':'PASS','public_files':7,'PNGs':6,'dimensions':[1080,1350],'source_hashes':15,'literal_private_paths_or_ids_or_known_secret_signatures':0,'independent_native_visual_review':True,'exhaustive_secret_detection_claimed':False,'thread_characters':[len(v) for v in story['threads']],'illustration_calls':0})
    seriespath=APP/'devlogs/series.json';series=read(seriespath);assert max(int(e['post_id'][1:]) for e in series['entries'])==45
    hist=BASE/'history/before-registration';hist.mkdir(parents=True)
    for p in [metadata,BASE/'stories.json',BASE/'source-receipt.json',seriespath]:shutil.copyfile(p,hist/p.name)
    story.update(status='draft',production='COMPLETE_DRAFT',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[]);write(metadata,story);write(BASE/'stories.json',{'id':BASE.name,'series_theme':story['series_theme'],'stories':[story]})
    facts.update(status='AI_REVIEWED_DRAFT',review=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix());write(BASE/'source-receipt.json',facts);write(metadata.parent/'sources.json',facts)
    series['entries'].append({'post_id':'L046','path':folder.name,'metadata':metadata.relative_to(ROOT).as_posix()});write(seriespath,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert result['topics']==46 and result['images']==276 and result['published']==6 and result['drafts']==40;save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    text='''# L046：量完投影，仍不急著改刀寬

文件ID：LAYER-L046-PUBLICATION｜2026-11-28｜本機草稿；作者未接受，未對外發布。

1. R040零生成：固定三格、完整部件、相機與刃根語意，Astra先確認搜尋區，才比較垂直刀軸的中段寬度。F03在網格最寬、實圖最窄；F02/F04彼此次序未變。
2. 鎖15份直接來源hash，包含事前契約、搜尋區核查、4374參數截線、9網格截面、全套131標準測試與其中8個本輪控制、未知／重播與結論。裁窗使用相同3倍顯示，無bboxfit。
3. 撰FB與三Threads，保留系列最大主題、作者既有hashtags。配圖用真正部件／成圖／網格截線；沒有為日誌再呼叫模型。
4. 一TXT六1080×1350PNG同層。Astra看全部六卡及文稿，抓兩處：131是全套、只有8直接驗本輪；截線裁圖比例字被切，卡面需完整標比例及搜尋框身份。
5. 保留初版TXT、metadata及渲染器備份的全部PNG，精確釐清文稿、卡4／5。第一次套文腳本cwd不符，讀stories前失敗、無部分改稿；之後renderer跑舊稿。錯誤留checks，改用APP絕對根後成功。
6. 複審最終TXT及卡4／5，其他四卡與首審SHA相同，15來源吻合；最終七檔hash鎖在review。允許整合草稿，不是作者接受或對外發布。
7. 登錄同series及唯一reader，檢查搜尋、六圖、FB＋三Threads精確複製及390寬無溢出。既有01–06雙平台發布不變；新稿保持draft。舊45篇文圖與凍結實驗另核hash保留。
8. root核實R040封存、全套量法控制、統一檢視器及正式來源後提交推送，讀回遠端ref與關鍵內容。下一輪同姿勢新舊F03來源對照尚未執行，完整八方向沒有因本輪量測而完成。

```mermaid
flowchart TD
A["R040實際量測與限制"] --> B["15來源hash／FB與三Threads"]
B --> C["六張真實截線與流程卡"]
C --> D["Astra兩處澄清；保留初版"]
D --> E["L046草稿／同一reader"]
```
'''
    with (BASE/'WORKFLOW.md').open('x',encoding='utf-8') as f:f.write(text)
    p=APP/'evidence/workflows/report-sources.json';src=read(p);src['sources'].append({'method':'L046-publication','source_md':(BASE/'WORKFLOW.md').relative_to(APP).as_posix()});write(p,src)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    event={'event_id':'EV-080','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L046_PROJECTED_WIDTH_DIAGNOSIS_REVIEWED_DRAFT','new_posts':1,'new_cards':6,'image_calls':0,'owner_acceptance':'NOT_REVIEWED','publication':'draft','record':(BASE/'source-receipt.json').relative_to(APP).as_posix()}
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-080' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
