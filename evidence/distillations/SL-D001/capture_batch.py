"""Retain generalized candidates with the installed developing-eval exporter.

No session transcript, private Inbox, Skill, Git or publication is written.
--verify reads only; existing candidate IDs are reused after partial capture.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))

def write_new(path,obj):
    b=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if path.exists():
        if path.read_bytes()!=b:raise ValueError('Conflicting retained bytes: '+path.name)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(b)

def git(*args):
    return subprocess.run(['git',*args],cwd=ROOT,check=True,capture_output=True).stdout

def sources(notes):
    baseline=git('rev-parse','HEAD').decode().strip()
    rows=[]
    for name in sorted({s for c in notes['cases']for s in c['sources']}):
        p=(ROOT/name).resolve()
        if not p.is_relative_to(ROOT.resolve())or not p.is_file():raise ValueError('Missing/external source: '+name)
        b=p.read_bytes()
        old=subprocess.run(['git','show','HEAD:'+name],cwd=ROOT,capture_output=True)
        same=old.returncode==0 and old.stdout==b
        last=git('log','-1','--format=%H','--',name).decode().strip()if old.returncode==0 else None
        rows.append({'path':name,'sha256':sha(b),'bytes':len(b),'origin_kind':'PROJECT_SOURCE',
                     'origin_basis':'DOCUMENTED','baseline_commit':baseline,
                     'source_commit':baseline if same else None,'last_touch_commit':last,
                     'source_state':'HEAD_BYTES_MATCH'if same else'WORKTREE_UNCOMMITTED',
                     'cases':[c['id']for c in notes['cases']if name in c['sources']]})
    return {'batch_id':notes['batch_id'],'baseline_commit':baseline,'sources':rows,
            'copy_policy':'Only paths/hashes retained; original experiment files stay in their Lab. No chat transcript copied.'}

def draft(c,version):
    return {
      'schema_version':'1.0','case_kind':c['kind'],'status':'candidate',
      'cloudskill_version':version,'export_time_pack_version':version,
      'historical_skill_version':'UNKNOWN','track_a_ref':None,
      'checked_against_skill_version':None,'runtime':'codex',
      'origin_kind':'FIELD_DISTILLED','origin_basis':'DOCUMENTED','source_case_id':c['id'],
      'task_summary':'[project-history] '+c['title'],
      'prompt_sanitized':c['prompt'],'expected_skills':[c['owner'],*c['adjacent']],
      'observed_skills':{'skills':[],'confidence':'inferred'},
      'failure_types':['validation_or_authority_boundary']if c['kind']=='negative'else[],
      'required_behaviors':c['required'],'forbidden_behaviors':c['forbidden'],
      'user_correction_sanitized':None,
      'outcome':c['lesson']+' 專案紀錄支持此有界經驗；未執行 Skill 效益或 RED/GREEN 比較。',
      'adjacent_boundary':c['counterexample'],
      'verification':{'build':'NOT RUN','test':'NOT RUN','device':'NOT RUN',
                      'project_artifacts':'DOCUMENTED; not rerun during mining',
                      'skill_behavior_eval':'NOT RUN'},
      'sanitization':{'status':'MANUAL_REQUIRED','raw_transcript_saved':False,
                      'replacements':['project and person identifiers removed','absolute paths and service locations omitted',
                                      'source artifact references retained only in separate project-side crosswalk'],
                      'note':'No owner-managed private sensitive-term policy resolved; generalization and built-in scan do not grant a privacy PASS.'},
      'review_notes':'Provisional Skill owner only; no current coverage-gap claim, no Skill patch, formal Eval, causal benefit, Inbox delivery or training approval.'}

def verify():
    notes=read(HERE/'case-notes.json');inventory=read(HERE/'SOURCES.json');cross=read(HERE/'CROSSWALK.json')
    ids={c['id']for c in notes['cases']}
    if len(ids)!=len(notes['cases']):raise ValueError('Duplicate source case')
    source_names=[r['path']for r in inventory['sources']]
    expected_sources={s for c in notes['cases']for s in c['sources']}
    if len(source_names)!=len(set(source_names))or set(source_names)!=expected_sources:raise ValueError('Source inventory differs from case source union')
    for r in inventory['sources']:
        p=(ROOT/r['path']).resolve()
        if not p.is_relative_to(ROOT.resolve())or sha(p.read_bytes())!=r['sha256']:raise ValueError('Source changed: '+r['path'])
    rows=cross['candidates']
    if len(rows)!=len(ids)or {r['source_case_id']for r in rows}!=ids:raise ValueError('Candidate mapping must be one row per case')
    if len({r['candidate_id']for r in rows})!=len(rows)or len({r['path']for r in rows})!=len(rows):raise ValueError('Duplicate candidate ID or path')
    for r in cross['candidates']:
        p=(ROOT/r['path']).resolve()
        if not p.is_relative_to((ROOT/'evidence').resolve())or sha(p.read_bytes())!=r['sha256']:raise ValueError('Candidate bytes changed')
        c=read(p)
        if c['source_case_id']!=r['source_case_id']or c['candidate_id']!=r['candidate_id']:raise ValueError('Candidate identity changed')
        if c['origin_kind']!='FIELD_DISTILLED'or c['observed_skills']['confidence']=='observed':raise ValueError('Unsupported confidence')
        if c['sanitization']['raw_transcript_saved']is not False:raise ValueError('Raw transcript forbidden')
    supplement=HERE/'SOURCE-SUPPLEMENT-A01.json'
    if supplement.exists():
        s=read(supplement);p=(ROOT/s['source_path']).resolve()
        if not p.is_relative_to(ROOT.resolve())or sha(p.read_bytes())!=s['source_sha256']:raise ValueError('Supplement source changed')
        selected=read(p)['entries'][s['selected_key']]
        if selected!=s['selected_record']:raise ValueError('Supplement selected entry changed')
    checksums=HERE/'SHA256SUMS'
    if checksums.exists():
        for line in checksums.read_text().splitlines():
            digest,name=line.split('  ',1)
            p=(HERE/name.removeprefix('./')).resolve()
            if not p.is_relative_to(HERE)or sha(p.read_bytes())!=digest:raise ValueError('Batch hash mismatch: '+name)
    return {'status':'PASS_SOURCE_AND_CANDIDATE_INTEGRITY_ONLY','cases':len(ids),'source_files':len(inventory['sources']),
            'supplemental_source_files':int(supplement.exists()),
            'candidate_files':len(cross['candidates']),'formal_evals':0,'skill_changes':0,'privacy':'MANUAL_REQUIRED','owner_review':'NOT_REVIEWED'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--verify',action='store_true')
    parser.add_argument('--exporter',type=Path);parser.add_argument('--pack-version')
    args=parser.parse_args()
    if args.verify:print(json.dumps(verify(),ensure_ascii=False));return
    if args.exporter is None or not args.exporter.is_file()or not args.pack_version:parser.error('capture requires --exporter and --pack-version')
    notes=read(HERE/'case-notes.json')
    if not(HERE/'SOURCES.json').exists():write_new(HERE/'SOURCES.json',sources(notes))
    records=[]
    for c in notes['cases']:
        d=draft(c,args.pack_version)
        found=[]
        for queue in ['candidates','manual-review','processed','rejected']:
            for p in (ROOT/'evidence'/queue).glob('*.json'):
                v=read(p)
                if v.get('source_case_id')==c['id']:found.append((p,v))
        if len(found)>1:raise ValueError('Multiple candidate payloads for source case')
        if not found:
            result=subprocess.run([sys.executable,'-X','utf8',str(args.exporter.resolve()),'--kind',c['kind'],'--input','-',
                       '--project-path',str(ROOT),'--host','codex','--non-interactive'],input=json.dumps(d,ensure_ascii=False),
                       cwd=ROOT,text=True,encoding='utf-8',capture_output=True)
            print(result.stdout.strip())
            if result.returncode:raise RuntimeError(result.stderr)
            for p in (ROOT/'evidence/manual-review').glob('*.json'):
                v=read(p)
                if v.get('source_case_id')==c['id']:found.append((p,v))
        if len(found)!=1:raise ValueError('Candidate not retained exactly once')
        p,v=found[0]
        records.append({'source_case_id':c['id'],'candidate_id':v['candidate_id'],'path':p.relative_to(ROOT).as_posix(),
                        'sha256':sha(p.read_bytes()),'kind':c['kind'],'proposed_owner':c['owner'],
                        'queue':p.parent.name,'disposition':'PENDING_PRIVACY_AND_OWNER_REVIEW',
                        'integration_scope':'NONE','formal_eval_refs':[],'skill_commit':None})
    write_new(HERE/'CROSSWALK.json',{'batch_id':notes['batch_id'],'export_time_pack_version':args.pack_version,
       'exporter_sha256':sha(args.exporter.read_bytes()),'historical_skill_loading':'UNKNOWN',
       'candidates':records,'external_inbox_delivery':'NOT_RUN','zip_created':False,'skill_adoption':'NOT_RUN'})
    print(json.dumps(verify(),ensure_ascii=False))

if __name__=='__main__':main()
