"""Guarded zero-article series initialization and owner-requested Pose status reset.

Never discards entries or existing ledgers; all preconditions are checked before writes.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]

def data(p):return json.loads(p.read_bytes())
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')

def main():
    registry_path=ROOT/'lab-registry.json';registry=data(registry_path);changes={};new_files={}
    for lab_id,tag in [('anatomy','ANATOMY'),('comparison','COMPARISON')]:
        lab=next(x for x in registry['labs'] if x['id']==lab_id)
        logs=ROOT/lab['devlogs'];path=ROOT/lab['series'];series=data(path)
        # Refuse any nonempty or unfamiliar pre-existing series state.
        if series.get('entries') not in (None,[]) or series.get('batches') not in (None,[]) or series.get('new_entries') not in (None,[]):
            raise ValueError('Existing article data must be preserved; initialization refused')
        if any(p.is_dir() for p in logs.iterdir()):raise ValueError('Article directories exist; initialization refused')
        if lab.get('publication_register') or lab.get('post_metadata_root'):raise ValueError('Publication authority already exists')
        relative=lab['research_root']+'/publications/'+tag+'-SERIES'
        ledger=ROOT/(relative+'/publication-status.json')
        if ledger.exists():raise FileExistsError('Never replace an existing publication ledger')
        new_files[ledger]=encoded({'id':tag+'-SERIES-PUBLICATION-REGISTER','version':1,
            'authority':'Owner-reported publication only; no posting dates or URLs tracked.','events':[]})
        lab.update(publication_register=relative+'/publication-status.json',post_metadata_root=relative+'/posts',article_layout='flat-post-files-v1')
        # Retain every existing field; entries comes only from verified-empty prior data.
        series.update(schema_version=2,layout='flat-post-files-v1',entries=series.get('entries',series.get('new_entries',[])),
            publication_authority='../research/publications/'+tag+'-SERIES/publication-status.json')
        changes[path]=encoded(series)
    changes[registry_path]=encoded(registry)
    pose=next(x for x in registry['labs'] if x['id']=='pose');ledger_path=ROOT/pose['publication_register'];ledger=data(ledger_path)
    if any(e['id']=='POSE-PUB-RESET-001' for e in ledger['events']):raise ValueError('Reset already recorded; do not repeat')
    numbers=[int(x['post_id'][1:]) for x in data(ROOT/pose['series'])['entries']]
    ledger['events'].append({'id':'POSE-PUB-RESET-001','source':'Current conversation: explicit owner reset for Muse republication',
        'verbatim_statements':['pose的都改成未發布好了, 到時候請muse重新發布'],
        'story_numbers':numbers,'reported_status':'unpublished','evidence_type':'OWNER_REPORTED',
        'platforms':['facebook','instagram','threads'],'reset_all_platforms':True,
        'note':'本地三平台改為未發布待Muse重發；保留原確認事件，不表示已刪除線上舊貼文。'})
    changes[ledger_path]=encoded(ledger)
    receipt=ROOT/'docs/migrations/PUBLICATION-PLATFORMS-20261215'
    if receipt.exists():raise FileExistsError('Initialization receipt already exists')
    # All mutation preconditions passed. Snapshot exact prior bytes before replacing current projections/config.
    rows=[]
    for path,new in changes.items():
        relative=path.relative_to(ROOT);old=path.read_bytes();target=receipt/'before'/relative
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(old)
        rows.append({'path':relative.as_posix(),'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':hashlib.sha256(new).hexdigest()})
    for path,new in new_files.items():path.parent.mkdir(parents=True,exist_ok=True);path.open('xb').write(new)
    for path,new in changes.items():path.write_bytes(new)
    (receipt/'initialization.json').write_bytes(encoded({'status':'GUARDED_UPDATE_APPLIED','changes':rows,
        'new_empty_ledgers':[p.relative_to(ROOT).as_posix() for p in new_files],
        'pose_reset_count':len(numbers),'existing_journal_entries_removed':0,'old_pose_events_preserved':True,
        'earlier_attempt':'Unexecuted command rejected by automatic review for unconditional empty-entry overwrite risk; this script first verifies no article data exists and never replaces an existing ledger.'}))
    print(json.dumps({'status':'APPLIED','existing_entries_removed':0,'pose_reset':len(numbers),'new_empty_series':2}))

if __name__=='__main__':main()
