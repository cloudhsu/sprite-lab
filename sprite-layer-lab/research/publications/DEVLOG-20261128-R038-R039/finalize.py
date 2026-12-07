"""Integrate the exact independently reviewed L045 seven-file draft."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,shutil,sys
from PIL import Image
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def write(path,value):path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def main():
    postpath=APP/'evidence/publications/LAYER-SERIES/posts/L045/post.json';story=read(postpath);folder=APP/story['folder']
    expected=['0ae6c9a580d4d9aa8b79f5925ef6e71df2f0efffc82db956d25766d6a86cee68','1e1df2017bfa30c8ee1d7bc7532e2a383adacf47b1fa6e472bf163ee51d92c7b',
        '6832b0e76c9137fcd89956d9d0dd461ee396f9cf439420a190911627e6e66b25','ad3faf454dd3778145a89cd4ebed4afa3dc2e96a05946d908fc0721a044e3487',
        '32d642c9d3b6f7779f69dde76851ab7de30f1138b232c91a85465f2fbdef1051','0e68a3b9f4f6d4a474501b30a69d996d6ea1d6d5a36d0a0dc95e547b7a1ad1ea']
    pngs=sorted(folder.glob('*.png'));assert len(pngs)==6 and [sha(p) for p in pngs]==expected
    assert sha(folder/'發文內容.txt')=='bb81515e81f166c0022a4e1f4c57a25b2728b1103e9e9cab19961af414ae8eda'
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())];assert len(public)==7
    save(BASE/'reviews/astra-final-review.json',{'source':'Actual existing /root/astra_art_review final L045 response;root transcription','draft_integration_approved':True,
        'six_native_PNGs_actually_reviewed':True,'revised_TXT_and_card5_rechecked':True,'other_five_cards_byte_equal_to_prior_review':True,'direct_source_hashes_verified':28,
        'final_public_hashes':public,'decision':'L045可整合為未發布草稿；模型名稱僅限工具回傳未提供，Astra圈區程式計數、0變動和待驗語意均已明確。材質候選仍退回，作者接受與外部發布未發生。'})
    facts_path=BASE/'source-receipt.json';facts=read(facts_path);assert len(facts['sources'])==28
    for row in facts['sources']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    hits=[name for name,pat in [('private_paths',r'[A-Z]:[\\/]|127\.0\.0\.1'),('internal_experiment_ids',r'R0\d{2}|L0\d{2}'),('known_secret_signatures',r'ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}')] if re.search(pat,text)]
    assert not hits
    for p in pngs:assert Image.open(p).size==(1080,1350)
    save(BASE/'checks/content-health.json',{'status':'PASS','categories_scanned':['private_paths','internal_experiment_ids','known_secret_signatures','account_private_words_visual','licence_claims_visual'],
        'literal_findings':hits,'public_files':7,'pngs':6,'each_png':[1080,1350],'AI_roles_disclosed':True,
        'image_text_review':'SixactualnativePNGs independentlyviewed byexistingAstra; noOCRclaim','source_assets':'Realresearchart, no desktop or otherprojectcaptures',
        'limits':'Draftcheck, not ownerpublication signoff; direct1xmotionstillUNKNOWN','thread_character_counts':[len(t) for t in story['threads']]})
    history=BASE/'history/before-registration';history.mkdir(parents=True);series_path=APP/'devlogs/series.json';series=read(series_path)
    assert max(int(v['post_id'][1:]) for v in series['entries'])==44
    for src,name in [(postpath,'post.json'),(BASE/'stories.json','stories.json'),(facts_path,'source-receipt.json'),(series_path,'series.json')]:shutil.copyfile(src,history/name)
    story.update(status='draft',production='COMPLETE_DRAFT',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[])
    write(postpath,story);write(BASE/'stories.json',{'id':BASE.name,'series_theme':story['series_theme'],'stories':[story]})
    facts['status']='AI_REVIEWED_DRAFT';facts['roles']['Astra']='既有會話核28來源、逐看六PNG與TXT，三處精確修正後複核；可整合draft，非作者接受'
    facts['review']=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix();write(facts_path,facts);write(postpath.parent/'sources.json',facts)
    series['entries'].append({'post_id':'L045','path':folder.name,'metadata':postpath.relative_to(ROOT).as_posix()});write(series_path,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert result['topics']==45 and result['images']==270 and result['published']==6 and result['drafts']==39
    save(BASE/'checks/series-sync.json',result);assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    p=APP/'00_START_HERE.md';value=p.read_text('utf-8');needle=' · [統計](evidence/experiments/R039/STATISTICS.md)。';assert value.count(needle)==1
    p.write_bytes(value.replace(needle,' · [統計](evidence/experiments/R039/STATISTICS.md) · [L045日誌](devlogs/index.html)（草稿）。').encode())
    p=APP/'evidence/workflows/report-sources.json';sources=read(p);sources['sources'].append({'method':'L045-publication','source_md':'evidence/publications/DEVLOG-20261128-R038-R039/WORKFLOW.md'});write(p,sources)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build
    build(APP)
    event={'event_id':'EV-078','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L045_TEMPORAL_CONTRAST_AND_REJECTED_RGB_MATERIAL_REVIEWED_DRAFT',
        'method_after':'0.28','new_posts':1,'new_cards':6,'new_illustration_image_calls':0,'research_image_calls':1,'new_formal_frames':0,
        'publication_state':'draft','owner_acceptance':'NOT_REVIEWED','record':'evidence/publications/DEVLOG-20261128-R038-R039/source-receipt.json'}
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-078' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    print(json.dumps(result))


if __name__=='__main__':main()
