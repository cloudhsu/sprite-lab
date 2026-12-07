"""Preregister representative source dependence and a conditional NW sequence."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DIRS=['N','NE','E','SE','S','SW','W','NW']

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    from source_policy import CAP_ID
    assert not (BASE/'contracts/trial-v1.json').exists()
    for n in ['inputs','contracts','checks','reviews','diagnostics','composites','sequences','previews']:(BASE/n).mkdir(exist_ok=True)
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    cat=read(APP/'viewer/catalog.json');parent=next(v for v in cat['versions'] if v['id']=='R016-V002');timeline=read(APP/'action-timeline.json')
    files={};rows=[]
    def pin(p,role):
        key=p.relative_to(APP).as_posix();files.setdefault(key,{'path':key,'sha256':sha(p),'bytes':p.stat().st_size,'role':role});return files[key]
    for direction in DIRS:
        frames=parent['directions'][direction]['frames'];assert len(frames)==8
        for i,f in enumerate(frames):
            assert f['id']==f'F{i+1:02}' and f['duration_ms']==timeline['frames'][i]['duration_ms']
            rp=(APP/'viewer'/f['composition_record']).resolve();ip=(APP/'viewer'/f['image']).resolve();r=read(rp)
            # All64 topology is inspected, but only prespecified16 + NW8 are
            # composited by this trial; do not inflate the diagnostic denominator.
            pin(rp,'Original recipe');pin(ip,'Original final raster')
            for layer in r['layers']:
                assert pin(APP/layer['source'],'Unedited source raster')['sha256']==layer['sha256']
            for role,cell in r.get('source_cells',{}).items():
                for key in ['path','raw']:
                    if key in cell:pin(APP/cell[key],'Complete parent '+role+' '+key)
            tops=[v for v in r['layers'] if v['id']==CAP_ID];assert len(tops)<=1
            masks=[];meta=[];window=[390,350,860,870]
            if tops:
                folder=(APP/tops[0]['source']).parent
                a=np.asarray(Image.open(APP/tops[0]['source']).convert('RGBA'));yy,xx=np.where(a[:,:,3]>=32);assert len(xx)
                # Viewing ROI only, never used to transform sprite or source.
                window=[max(0,int(xx.min())-30),max(0,int(yy.min())-30),min(1254,int(xx.max())+31),min(1254,int(yy.max())+31)]
                for name in ['BODY-old-plate-erased-mask512.png','BODY-cloth-copy-mask512.png','cap-visible-scope-mask512.png','actual-BODY-cap-visible-aperture512.png','actual-far-cap-visible-aperture512.png']:
                    p=folder/name
                    if p.exists():
                        pin(p,'Historical cleanup or visible aperture, not source identity proof');b=np.asarray(Image.open(p).convert('L'));masks.append({'path':p.relative_to(APP).as_posix(),'nonzero_pixels':int(np.count_nonzero(b)),'pixels':int(b.size)})
                for p in sorted(folder.glob('*registration.json')):
                    pin(p,'Historical registration metadata only');meta.append(p.relative_to(APP).as_posix())
            rows.append({'direction':direction,'id':f['id'],'phase':timeline['frames'][i]['phase'],'duration_ms':f['duration_ms'],'recipe':rp.relative_to(APP).as_posix(),'image':ip.relative_to(APP).as_posix(),'layer_order':[v['id'] for v in r['layers']],'layer_count':len(r['layers']),'named_new_cap_count':len(tops),'source_ablation_applicable':bool(tops),'cleanup_and_aperture_masks':masks,'registration_metadata':meta,'pivot':r['pivot'],'display_native_window':window,'BODY_source_phase':r.get('F06_BODY_source_phase')})
    assert len(rows)==64
    representative=[v for v in rows if v['id'] in ['F03','F05']];assert len(representative)==16
    assert sum(v['source_ablation_applicable'] for v in representative)==12
    for name,path in [('METHOD-used.md','METHOD.md'),('hold-before.json','runtime/generation-hold.json')]:
        shutil.copyfile(APP/path,BASE/'inputs'/name);pin(APP/path,'Current context snapshot')['copy']='inputs/'+name
    for path in ['action-timeline.json','actors.json','evidence/experiments/R016/compose_caps.py','evidence/experiments/R047/checkpoints/C001/inventory.json']:
        pin(APP/path,'Prior source/timing/role authority')
    save(BASE/'inputs/source-index.json',{'source_commit':'7b2986a13850eba297eec99e0e2cb774ca4852a2','version':'R016-V002','topology_frames':rows,'representative_cases':representative,'files':list(files.values()),'original64_layer_placements':sum(v['layer_count'] for v in rows),'identity_warning':'Cleanup mask count and legacy cleared filename do not prove cap absent; actual visible BODY and composite are reviewed separately.'})
    save(BASE/'reviews/astra-exploration.json',{'source':'Existing /root/astra_art_review response before R048 contract, root transcription','scope':'16 actual F03/F05 cells; 12 in-memory ablations with original survivor order; not this trial artifacts or all64 visual validation','observations':{'N_F03':'Newcap needed: removing it leaves dark sleeve seat','N_F05':'Visible old silver BODYcap with dark outline/loweredge survives; phase-specific exception worth checking','NE_both':'Retained oldcap, consistent with R047','E_SE_S_both':'Removing cap leaves cloth/dark patches and loses visible metal','NW_both':'Narrow inkoutlined oldcap remains by hair/collar; newtop brighter and stepped; NW/F05 recommended bounded trial','W_SW':'No independent newcap; last RIGHT-front is arm/weapon and must remain'},'recommended':'NW/F05 first, NW/F03 reference. FullNW expansion requires allphase preflight.','owner_acceptance':'NOT_REVIEWED'})
    save(BASE/'contracts/trial-v1.json',{'id':'R048-PHASE-SPECIFIC-CAP-DEPENDENCE','status':'PREREGISTERED_BEFORE_DIAGNOSTIC_EXPORT','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.33','hypothesis':'Actual retained component identity, not direction name or cleanup-label/alpha, determines whether a newcap is redundant. N/F03 and N/F05 may differ. NW omission may improve bright stepped duplicate edges while preserving hair/collar occlusion.','source_index_sha256':sha(BASE/'inputs/source-index.json'),'inputs':list(files.values()),'fixed':'SourceRGBA, all placements, surviving relative order, canvas1254,pivot, complete parent arm/hand/weapon, phase timing. No image generation or pixel edits.','factors':'Only presence/absence of exact named NEW-PAULDRON-above-sleeve source, separately per case; no arbitrary last-layer removal.','stage_A':{'controls':16,'applicable_ablations':12,'not_applicable':4,'frames':['F03','F05'],'directions':DIRS,'outputs':'Diagnostic only, not accepted repair or12independent art candidates'},'stage_B_conditional':{'direction':'NW','policy_candidates_max':1,'logical_exposures':8,'expected_unique_contents':7,'gate':'Existing Astra examines every distinct NW BODYcap/occlusion before export. If any phase cannot supply recognizable cap and join, retain representative diagnostics, do not force full direction.','treatment':'Omit eachphase own named redundant topcap; no source edit/maskcloning; keep all remaining sources and sequence timing','not_a_test':'No N/F05 repair or perphase exceptions exported in this trial; N remains source-dependency evidence only'},'budgets':{'image_calls':0,'new_raster_source_layers':0,'new_direction_policy_candidates_max':1,'retries':0},'program_criteria':['All16control RGBA equal original','Only exact named source removed; absent ->NA unchanged; duplicate ID rejected','Differences contained in actual pasted source alpha support','Existing64 finals/catalog untouched','All source bytes and hold unchanged','Forconditional NW:8exposures745ms,F08byte reuseF01,exactAPNGdecode'], 'art_criteria':['Retained source is recognizable armor and meets sleeve/body, not merely opaque cloth','NW hair/collar continue to occlude farshoulder plausibly','No new floatingcap, clothcut or backgroundhole in three backgrounds and512 wholebody','Ordered allphase cap design family if fullNW candidate exported'], 'stop':['Any hash/replay/support violation','Ambiguous source ID','Unverified NW phase or newly observed join/occlusion defect: keep failure and stop fullNW expansion','No selective retuning after outcome'], 'statistics':'64 topology records are not64 anatomy passes;16 controls,12 ablationdiagnostics and4NA separate;NW directioncandidate conditional andnot8imagecalls. AI vsowner separate.','owner_review':{'status':'NOT_REVIEWED'},'live1x_subjective_motion':'UNKNOWN','generation_hold':'Preserve active existing hold; R043 moderation failure not retried, prompt not altered, no alternate route.'})
    print(json.dumps({'status':'R048_PREREGISTERED','source_files':len(files),'topology_cells':64,'controls_planned':16,'ablations_planned':12,'NA':4,'contract_sha256':sha(BASE/'contracts/trial-v1.json')}))

if __name__=='__main__':main()
