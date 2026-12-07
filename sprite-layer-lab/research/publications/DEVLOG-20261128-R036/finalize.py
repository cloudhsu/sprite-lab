"""Register the independently reviewed L044 draft without changing owner posts."""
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
    postpath=APP/'evidence/publications/LAYER-SERIES/posts/L044/post.json';story=read(postpath);folder=APP/story['folder']
    expected=['8fa73d41da8a2fee3b930995b31e85538621c0fa8d82c61ae10764134fda2cd3','b5bb097aa849051692b5f89b4b171445683130a59ff493b77df5a8399a1e60e9',
        'b075e85618ea4b1fa4fc7e799c91b9230b681b57653a3304b6ac3240b8b98b5a','96f166fd9b2ea07abb8d92c32bf47278db82c02e5cf7399c76c3df9dffd09088',
        'ae3241d63326d7d7237ca1da3a12ebc50033809bd2d806489fad50ce4864d2df','11bc7925eb060b67672ae66bed5379b53753896b5814ab795d56c49e6e1abc10']
    pngs=sorted(folder.glob('*.png'));assert len(pngs)==6 and [sha(p) for p in pngs]==expected
    assert sha(folder/'發文內容.txt')=='596dfd7e0758fb0ca281c3a92ea6db2a3f05a7e07209b50386797369fcdcf5fc'
    public=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())];assert len(public)==7
    save(BASE/'reviews/astra-final-review.json',{'source':'Actual existing /root/astra_art_review final response; root transcription',
        'draft_integration_approved':True,'six_cards_actually_reviewed':True,'changed_card4_and_TXT_rechecked':True,
        'other_five_cards_byte_equal_to_previous_review':True,'source_hashes_verified':19,'final_public_hashes':public,
        'decision':'L044可整合未發布草稿；兩項修正已核，無剩餘阻擋。作者尚未接受，未對外發文。'})
    facts_path=BASE/'source-receipt.json';facts=read(facts_path)
    for row in facts['sources']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
    text=(folder/'發文內容.txt').read_text('utf-8-sig');assert text==story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    hits=[name for name,pat in [('private_paths',r'[A-Z]:[\\/]|127\.0\.0\.1'),('internal_experiment_ids',r'R0\d{2}|L0\d{2}'),('known_secret_signatures',r'ghp_[A-Za-z0-9]+|sk-[A-Za-z0-9]{20,}')] if re.search(pat,text)]
    assert not hits
    for p in pngs:assert Image.open(p).size==(1080,1350)
    save(BASE/'checks/content-health.json',{'status':'PASS','categories_scanned':['private_paths','internal_experiment_ids','known_secret_signatures','account_private_words_visual','licence_claims_visual'],
        'literal_findings':hits,'public_files':7,'pngs':6,'each_png':[1080,1350],'AI_roles_disclosed':True,
        'image_text_review':'Six actual PNGs independently reviewed by existing Astra; no OCR claim','source_assets':'Actual fixed research crops, no desktop captures',
        'scope':'Local draft checks, not owner/publication sign-off','thread_character_counts':[len(t) for t in story['threads']]})
    history=BASE/'history/before-registration';history.mkdir(parents=True)
    series_path=APP/'devlogs/series.json';series=read(series_path);assert max(int(v['post_id'][1:]) for v in series['entries'])==43
    for src,name in [(postpath,'post.json'),(BASE/'stories.json','stories.json'),(facts_path,'source-receipt.json'),(series_path,'series.json')]:shutil.copyfile(src,history/name)
    story.update(status='draft',production='COMPLETE_DRAFT',independent_review='AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED',published_platforms=[])
    write(postpath,story);write(BASE/'stories.json',{'id':BASE.name,'series_theme':story['series_theme'],'stories':[story]})
    facts['status']='AI_REVIEWED_DRAFT';facts['roles']['Astra']='既有會話核19來源、逐看六PNG與TXT，修兩處文字後複核；可整合草稿，非作者接受'
    facts['review']=(BASE/'reviews/astra-final-review.json').relative_to(ROOT).as_posix();write(facts_path,facts);write(postpath.parent/'sources.json',facts)
    series['entries'].append({'post_id':'L044','path':folder.name,'metadata':postpath.relative_to(ROOT).as_posix()});write(series_path,series)
    sys.path.insert(0,str(ROOT/'tools'));from devlog_series import sync
    result=sync(ROOT);assert result['topics']==44 and result['images']==264 and result['published']==6 and result['drafts']==38
    save(BASE/'checks/series-sync.json',result)
    assert public==[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(folder.iterdir())]
    sources_path=APP/'evidence/workflows/report-sources.json';sources=read(sources_path)
    sources['sources'].append({'method':'L044-publication','source_md':'evidence/publications/DEVLOG-20261128-R036/WORKFLOW.md'});write(sources_path,sources)
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build
    build(APP)
    event={'event_id':'EV-074','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'L044_GENERATED_CONTACT_WINDOW_JOIN_REVIEWED_DRAFT',
        'method_after':'0.26','new_posts':1,'new_cards':6,'new_image_calls_for_publication':0,'research_image_calls':2,
        'new_final_frames':0,'publication_state':'draft','owner_acceptance':'NOT_REVIEWED','record':'evidence/publications/DEVLOG-20261128-R036/source-receipt.json'}
    evolution=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-074' for v in evolution.read_text('utf-8').splitlines() if v.strip())
    with evolution.open('a',encoding='utf-8') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    print(json.dumps(result))


if __name__=='__main__':main()
