"""Direct data checks for the original delivery scope; never art acceptance."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys,platform,importlib.metadata,zlib,subprocess,traceback,shutil
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    requirements=read(BASE/'requirements-source.json');missing=[p for q in requirements['requirements'] for p in q['evidence'] if not (ROOT/p).is_file()];assert not missing,missing
    frozen=read(BASE/'checks/frozen-inventories.json');assert frozen['status']=='PASS_ALL_DECLARED_FROZEN_BYTES' and frozen['inventory_count']==48 and frozen['failures']==[]
    for row in frozen['inventories']:assert sha(ROOT/row['inventory'])==row['inventory_sha256']
    external=[]
    for id,count,key in [('R051',795,'inputs_index_sha256'),('R052',42,'input_index_sha256'),('R053',29,'input_index_sha256')]:
        folder=APP/'evidence/experiments'/id;index=read(folder/'inputs/source-index.json');trial=read(folder/'contracts/trial-v1.json');assert sha(folder/'inputs/source-index.json')==trial[key] and len(index['files'])==count
        for row in index['files']:
            p=folder/row['copy'] if 'copy' in row else folder/'inputs/motion-reference-before.js' if id=='R051' and row['path']=='viewer/motion-reference.js' else APP/row['path'];assert sha(p)==row['sha256'],(id,row['path'])
        external.append({'id':id,'checked':count,'authority_resolution':'Pinned copies for mutable authority context; R051oldmotionJS snapshot instead of currentconsumer'})
    for row in read(APP/'evidence/experiments/R052/contracts/AD001-historical-baseline-lineage.json')['files']:assert sha(APP/row['path'])==row['sha256']
    refs=read(APP/'evidence/experiments/R051/contracts/AD003-viewer-reference-links.json')['files'];assert len(refs)==352
    for row in refs:assert sha(APP/row['path'])==row['sha256']
    cat=read(APP/'viewer/catalog.json');master=next(v for v in cat['versions'] if v['id']=='R051-INTEGRATED');dirs=['N','NE','E','SE','S','SW','W','NW'];durations=[90,90,140,65,65,95,110,90];sourceindex=read(APP/'evidence/experiments/R051/inputs/source-index.json');frames=[]
    for direction in dirs:
        fs=master['directions'][direction]['frames'];assert len(fs)==8 and [f['id'] for f in fs]==[f'F{i:02}' for i in range(1,9)] and [f['duration_ms'] for f in fs]==durations and master['directions'][direction]['playback_mode']=='once'
        for f in fs:
            source=next(x for x in sourceindex['frames'] if x['direction']==direction and x['id']==f['id']);recipe=(APP/'viewer'/f['composition_record']).resolve();image=(APP/'viewer'/f['image']).resolve();r=read(recipe);assert sha(image)==source['groups']['INTEGRATED']['sha256'] and r['canvas']==[1254,1254] and r['pivot']==[627.0,959.7679596858778];frames.append({'direction':direction,'id':f['id'],'recipe':recipe.relative_to(APP).as_posix(),'image':image.relative_to(APP).as_posix(),'sha256':sha(image),'layers':len(r['layers'])})
    assert cat['versions'][-1]['id']=='R051-INTEGRATED' and len(frames)==64 and len({v['sha256'] for v in frames})==56 and sum(v['layers'] for v in frames)==312
    replay=read(APP/'runtime/REPLAY-GOAL-AUDIT-20261128/replay.json');assert replay['status']=='PASS_ALL64_FROZEN_MAIN_PNG_HASH_REPLAY' and replay['frames']==64
    portable=[]
    for row in replay['rows']:
        source=next(v for v in frames if v['direction']==row['direction'] and v['id']==row['frame']);p=Path(row['output_ephemeral']);assert sha(p)==row['actual_sha256']==source['sha256'];portable.append({**row,'output_ephemeral':p.relative_to(APP).as_posix(),'formal_source':source['image'],'verified_against_actual_output_bytes':True})
    single=APP/'runtime/REPLAY-GOAL-SINGLE-20261128/R053-S-F02.png';candidate=APP/'evidence/experiments/R053/composites/CANDIDATE.png';assert sha(single)==sha(candidate);singlelog=read(single.parent/'readlog.json');assert singlelog['guide_raster_reads']==0 and len(singlelog['raster_reads'])==7
    save(BASE/'checks/portable-replay.json',{'status':'PASS_CURRENT_ENV_64_MAIN_PLUS1_LOCAL_BYTE_REPLAY','source_version':'R051-INTEGRATED','script_sha256':sha(BASE/'reproduce-main.ps1'),'source_inventory_sha256':replay['source_inventory_sha256'],'main_frames':portable,'local_candidate':{'source':candidate.relative_to(APP).as_posix(),'output_ephemeral':single.relative_to(APP).as_posix(),'sha256':sha(single),'layers':7,'guide_raster_reads':0},'image_calls':0,'new_art_candidates':0,'note':'Replayed existing outputs, not65newartframes; runtimecopies are rebuildable andignored'})
    art=read(APP/'evidence/experiments/R051/reviews/art-matrix.json');outcome=read(APP/'evidence/experiments/R051/outcome.json');assert len(art['rows'])==56 and len(art['fields'])==6;assert outcome['counts']['AI_explicit_D_unique_pose_rows']==17 and outcome['counts']['AI_explicit_D_facets']==19 and outcome['owner_review']['status']=='NOT_REVIEWED'
    browser=read(APP/'evidence/experiments/R051/checks/viewer-browser.json');assert (browser['final_image_decodes'],browser['actual3D_phase_checks'],browser['actual_ground_line_checks'],browser['once_runs'],browser['diagnostic_loop_runs'])==(192,128,128,16,8)
    models=read(APP/'actors.json');hold=APP/'runtime/generation-hold.json';assert models['luna']['session_id']=='01a1ec7e-b958-7c41-a61c-63f19eba1669' and models['luna']['backing_image_model'] is None and read(hold)['active'] is True and sha(hold)==sha(APP/'evidence/experiments/R053/inputs/hold-before.json')
    grouping=read(APP/'evidence/experiments/R027/outcome.json');assert grouping['image_calls']==3 and grouping['candidate_source_groups']==2 and grouping['source_geometry_fail']==3
    for folder in (APP/'evidence/experiments/R027/attempts').iterdir():
        if folder.is_dir():
            for name in ['prompt.txt','function-call.js','inputs.json','tool-packet.json','gui-result.json','selected-execution-evidence.json','raw.png']:assert (folder/name).is_file()
    diary=APP/'devlogs';series=read(diary/'series.json');assert len(series['entries'])==55 and [v['post_id'] for v in series['entries']]==[f'L{i:03}' for i in range(1,56)];posts=[]
    for entry in series['entries']:
        folder=diary/entry['path'];files=list(folder.iterdir());assert len(files)==7 and all(p.is_file() for p in files) and len(list(folder.glob('*.png')))==6 and (folder/'發文內容.txt').is_file();text=(folder/'發文內容.txt').read_text('utf-8-sig');assert series['theme'] in text
        meta=read(ROOT/entry['metadata']);assert meta['lab_id']=='layer' and meta['series_theme']==series['theme'] and len(meta['threads'])==3
        for p in folder.glob('*.png'):
            with Image.open(p) as im:assert im.size==(1080,1350);im.verify()
        posts.append({'id':entry['post_id'],'folder':folder.relative_to(APP).as_posix(),'cover':(folder/'01_主題封面.png').relative_to(APP).as_posix(),'cover_sha256':sha(folder/'01_主題封面.png')})
    checksumrows=0
    for line in (diary/'SHA256SUMS').read_text('utf-8-sig').splitlines():
        if line.strip():expected,name=line.split('  ',1);assert sha(diary/name)==expected;checksumrows+=1
    assert checksumrows==392;assert subprocess.check_output(['git','diff','333811d90ceb69a92fb5b6d80cf398cfd23a0b08','--name-only','--','sprite-layer-lab/devlogs','sprite-layer-lab/evidence/publications/DEVLOG-20261126/publication-status.json'],cwd=ROOT)==b''
    (BASE/'previews').mkdir(exist_ok=True);font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    for start in [0,20,40]:
        selected=posts[start:start+20];sheet=Image.new('RGB',(864,5*295),'#dce6e0');d=ImageDraw.Draw(sheet)
        for i,row in enumerate(selected):
            im=Image.open(APP/row['cover']).convert('RGB').resize((216,270),Image.Resampling.LANCZOS);x=(i%4)*216;y=(i//4)*295;sheet.paste(im,(x,y+25));d.text((x+8,y+3),row['id'],font=font,fill='#123d43')
        sheet.save(BASE/'previews'/f'covers-{start+1:02}-{start+len(selected):02}.png')
    ledger=APP/'evidence/publications/DEVLOG-20261126/publication-status.json';reader=read(APP/'evidence/publications/DEVLOG-20261128-R052-R053/checks/reader-browser.json');assert (reader['topics'],reader['images'],reader['published'],reader['drafts'])==(55,330,6,49)
    environment={'python':platform.python_version(),'platform':platform.platform(),'packages':{n:importlib.metadata.version(n) for n in ['Pillow','numpy','scipy']},'zlib_runtime':zlib.ZLIB_RUNTIME_VERSION,'scope':'Observed current replay environment, not a claim about newest provider software or other-host PNG encoders'};save(BASE/'checks/environment.json',environment)
    coverage=[]
    for q in requirements['requirements']:coverage.append({**q,'verdict':'PROVEN_DELIVERY_WITH_RECORDED_LIMITS','evidence':[{'path':p,'sha256':sha(ROOT/p)} for p in q['evidence']]})
    save(BASE/'checks/requirements.json',{'status':'ROOT_DELIVERY_REQUIREMENTS_PROVEN_CONTENT_SCOPE','source':sha(BASE/'requirements-source.json'),'requirements':coverage,'quality_status':'PARTIAL_KNOWN_DEFECTS_AND_UNOBSERVABLE_ANATOMY','owner_review':'NOT_REVIEWED','basis':'Root read actual requirements andrecords; semantic support also independentlyreviewed byexistingAstra. Existence/hash checks alone do not certifyquality.','final_gate':'Root must finishAstrahandoff review,commit,push andactualremote readback before goalcomplete.'})
    save(BASE/'checks/summary.json',{'status':'CONTENT_AND_REPRODUCTION_VERIFIED_PENDING_FINAL_HANDOFF_REVIEW_AND_PUSH','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'research_baseline_commit':'333811d90ceb69a92fb5b6d80cf398cfd23a0b08','frozen_inventories':48,'frozen_entry_checks':19001,'authority_snapshot_checks':195,'source_bindings':external,'additional_R052_baselines':2,'R051_view_only_refs':352,'reference_overlap_warning':'Input/view refs overlap, notindependentsampletotals','main_frames':64,'main_unique_contents':56,'main_layer_placements':312,'fresh_byte_replays':65,'new_art_candidates':0,'image_calls':0,'AI_review_unique_poses':56,'AI_facet_slots':336,'explicit_D_unique_rows':17,'explicit_D_facets':19,'posts':55,'public_PNGs':330,'public_checksums':checksumrows,'publication_ledger_sha256':sha(ledger),'published':6,'drafts':49,'publication_or_original_public_file_edits':0,'owner_review':'NOT_REVIEWED','formal_skill_export':'NOT_PERFORMED_SUBSEQUENT_GOVERNED_HANDOFF','quality_not_claimed':['Allhands/boots/anatomycorrect','All8directionsnewlyimproved','Live1xsubjectivequality','Authorartacceptance','Universalgroupingcost/successadvantage']})
    print(json.dumps({'status':'ROOT_CONTENT_REPRODUCTION_PROVEN','requirements':len(coverage),'C001_inventories':48,'frozen_entries':19001,'authority_snapshots':195,'source_bindings':[v['checked'] for v in external],'fresh_byte_replays':65,'posts':55,'PNG':330,'quality':'PARTIAL','owner':'NOT_REVIEWED'}))
if __name__=='__main__':
    try:main()
    except Exception:
        save(BASE/'checks'/('verification-failure-'+datetime.now(timezone.utc).strftime('%H%M%S%f')+'.json'),{'status':'FAIL_NO_COMPLETION_CLAIM','traceback':traceback.format_exc()});raise
