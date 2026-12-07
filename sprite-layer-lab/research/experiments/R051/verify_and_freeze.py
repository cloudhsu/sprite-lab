"""Full eight-direction replay, source/UI amendments, and honest review coverage."""
from datetime import datetime,timezone
import json,sys,shutil,subprocess
import numpy as np
from PIL import Image
from prepare import BASE,APP,ROOT,DIRS,read,save,sha
from export import validate_inputs
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists();assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_EIGHT_DIRECTION_PACKAGE_WITH_KNOWN_LIMITS'
    trial=read(BASE/'contracts/trial-v1.json');validate_inputs(trial,context_after=True)
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.37.md') and sha(APP/'action-catalog.json')==sha(BASE/'inputs/action-catalog-after-v5.json')
    for row in read(BASE/'contracts/AD003-viewer-reference-links.json')['files']:assert sha(APP/row['path'])==row['sha256']
    added=read(BASE/'contracts/AD005-display-window-provenance.json');assert sha(APP/added['source_path'])==added['source_sha256']
    assert read(BASE/'checks/viewer-browser.json')['status'].startswith('PASS_ALL8') and read(BASE/'checks/ground-browser.json')['status'].startswith('PASS_CURRENT') and read(BASE/'checks/default-entrypoint.json')['default_version']=='R051-INTEGRATED'
    replay=APP/'runtime/REPLAY-R051';assert not replay.exists();replay.mkdir();outputs=[];durations=trial['playback']['durations_ms']
    for direction in DIRS:
        for group in ['CONTROL','INTEGRATED']:
            folder=replay/group/direction;folder.mkdir(parents=True);images=[]
            for i in range(1,9):
                key=f'F{i:02}';p=BASE/'composites'/group/direction/(key+'.json');recipe=read(p);image,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];out=folder/(key+'.png')
                if i==8:assert np.array_equal(np.asarray(image),np.asarray(images[0]));shutil.copyfile(folder/'F01.png',out)
                else:image.save(out)
                assert sha(out)==recipe['final_sha256']==sha(p.with_suffix('.png'));outputs.append({'path':p.with_suffix('.png').relative_to(BASE).as_posix(),'sha256':sha(out),'byte_equal':True});images.append(image)
            small=[im.resize((512,512),Image.Resampling.NEAREST) for im in images]
            for mode,plays in [('once',1),('diagnostic-loop',0)]:
                name=group+'-'+direction+'-512-'+mode+'.apng';out=replay/name;small[0].save(out,format='PNG',save_all=True,append_images=small[1:],duration=durations,loop=plays,disposal=0,blend=0);assert sha(out)==sha(BASE/'previews'/name);outputs.append({'path':'previews/'+name,'sha256':sha(out),'byte_equal':True})
        sheet=Image.new('RGBA',(5016,2508))
        for i in range(1,9):
            image=Image.open(BASE/'composites/INTEGRATED'/direction/f'F{i:02}.png').convert('RGBA');sheet.paste(image,(((i-1)%4)*1254,((i-1)//4)*1254))
        out=replay/(direction+'-native-4x2.png');sheet.save(out);assert sha(out)==sha(BASE/'atlases'/out.name);decoded=Image.open(BASE/'atlases'/out.name).convert('RGBA')
        for i in range(1,9):
            x=((i-1)%4)*1254;y=((i-1)//4)*1254;assert np.array_equal(np.asarray(decoded.crop((x,y,x+1254,y+1254))),np.asarray(Image.open(BASE/'composites/INTEGRATED'/direction/f'F{i:02}.png').convert('RGBA')))
        outputs.append({'path':'atlases/'+out.name,'sha256':sha(out),'byte_equal':True})
    assert len(outputs)==168
    parents=[]
    for name,count in [('R047',124),('R048',232),('R049',73),('R050',122)]:
        folder=BASE.parent/name;cp=folder/'checkpoints/C001/inventory.json';iv=read(cp);assert len(iv['files'])==count
        for row in iv['files']:assert sha(folder/row['path'])==row['sha256']
        parents.append({'round':name,'files':count,'inventory_sha256':sha(cp)})
    parent='849f35a0588ca96ae2d9585c63e58909baed4f03';old=json.loads(subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));original=next(v for v in old['versions'] if v['id']=='R016-V002');assert original==next(v for v in read(APP/'viewer/catalog.json')['versions'] if v['id']=='R016-V002')
    paths=[(APP/'viewer'/f['image']).resolve().relative_to(ROOT).as_posix() for d in original['directions'].values() for f in d['frames']];assert len(paths)==64
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for p in paths:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    art=read(BASE/'reviews/art-matrix.json');assert len(art['rows'])==56
    save(BASE/'checks/replay.json',{'status':'PASS_ALL168_BYTE_REPLAYS_AND_ORIGINAL64_PRESERVATION','outputs':outputs,'byte_equal_outputs':168,'PNG_frames':128,'APNG_packages':32,'native_atlases':8,'original_R016_64_PNGs_byte_equal_parent':64,'R016_catalog_entry_unchanged':True,'parents_preserved':parents,'hold_byte_unchanged':True,'no_new_source_pixel_xy_or_order_changes':True,'mainonce_and_diagnosticloop_separate':True,'art_review_scope':'56uniqueAIrows,336facets; knownD17rows19facets. Noowneracceptance orcertifiedhand/footidentity','source_guard_limit':'No directguideRGBAread; doesnotcertifyshapesalreadybakedinsidehistoricalAIart.'})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R051/'
    for direction in DIRS:
        record_event(APP,{'event_id':'R051-'+direction+'-ARCHIVE','round_id':'R051','actor':'root+existingAstra','action':'atk01','direction':direction,'frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收','reason':'技術完整性與美術／人體接受分開，未把原版保留或未知當通過','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'outcome.json',prefix+'WORKFLOW.md',prefix+'reviews/art-matrix.json',prefix+'checks/replay.json'],'checks':[{'name':'source_replay','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'sequence_playback','verdict':'PASS','source':prefix+'checks/viewer-browser.json'},{'name':'AI_local_fields','verdict':'REVIEW','source':prefix+'reviews/art-matrix.json'}],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R051-C001','status':'FROZEN_ALL8_DIAGNOSTIC_INTEGRATION_WITH_KNOWN_DEFECTS','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.36','method_after':'0.37','image_calls':0,'new_art_frame_candidates':0,'integration_bundles':1,'owner_review':{'status':'NOT_REVIEWED'},'files':files,'corrections':'Append amendments, never rewrite frozen evidence'})
    print(json.dumps({'status':'FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json'),'byte_replays':168,'original64_preserved':64,'AI_unique_rows':56}))

if __name__=='__main__':main()
