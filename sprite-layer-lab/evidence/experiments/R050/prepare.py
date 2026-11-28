"""Preregister a full NW source policy, retaining the verified phase7 exception."""
from pathlib import Path
import hashlib,json,shutil,copy
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    assert not (BASE/'contracts/trial-v1.json').exists()
    for n in ['inputs','contracts','checks','reviews','composites','previews','sequences']:(BASE/n).mkdir(exist_ok=True)
    frozen=APP/'evidence/experiments/R049/checkpoints/C001/inventory.json';assert sha(frozen)=='5f3c3462c776b63ee148cced4838969bf446a4f1b68acdf4dc6f7b51519a74d7';iv=read(frozen)
    for row in iv['files']:assert sha(frozen.parents[2]/row['path'])==row['sha256']
    idx=read(APP/'evidence/experiments/R048/inputs/source-index.json');rows=[v for v in idx['topology_frames'] if v['direction']=='NW'];assert len(rows)==8
    files={};frames=[];timeline=read(APP/'action-timeline.json')
    def pin(p,role):
        key=p.relative_to(APP).as_posix();files.setdefault(key,{'path':key,'sha256':sha(p),'bytes':p.stat().st_size,'role':role});return files[key]
    for i,row in enumerate(rows):
        parent=read(APP/row['recipe']);assert row['id']==f'F{i+1:02}' and row['duration_ms']==timeline['frames'][i]['duration_ms']
        tops=[v for v in parent['layers'] if v['id']=='NEW-PAULDRON-above-sleeve'];assert len(tops)==1
        if row['id']=='F07':
            candidate=read(APP/'evidence/experiments/R049/composites/E.json');pin(APP/'evidence/experiments/R049/composites/E.json','Frozenlocalcandidate E recipe');pin(APP/'evidence/experiments/R049/composites/E.png','FrozenlocalE expectedframe');layers=copy.deepcopy(candidate['layers']);assert len(layers)==6
            policy='Use frozenR049E exactly: originalBODYcore afterRIGHT-front, allmixededgesstayBODY'
        else:
            layers=copy.deepcopy([v for v in parent['layers'] if v['id']!='NEW-PAULDRON-above-sleeve']);policy='Only omitthisphase redundantnewcap; alloriginalsurvivorbytes/xy/order unchanged'
        for p,role in [(APP/row['recipe'],'Originalrecipe'),(APP/row['image'],'Originalcontrolframe')]:pin(p,role)
        for layer in parent['layers']+layers:assert pin(APP/layer['source'],'Originalor frozenR049derived source')['sha256']==layer['sha256']
        if parent.get('complete_RIGHT_source_preserved'):pin(APP/parent['complete_RIGHT_source_preserved'],'RetainedcompleteunoccludedRIGHTparent')
        if parent.get('scene_mesh'):pin(APP/parent['scene_mesh'],'Same3Dperspectivecomparison, notfinalRGBA')
        for layer in parent.get('unscoped_source_layers',[]):pin(APP/layer['source'],'Completeunscopedparentcomponent')
        frames.append({**copy.deepcopy(row),'candidate_layers':layers,'candidate_layer_count':len(layers),'policy':policy,'retained_omitted_top':tops[0],'candidate_expected_png':'evidence/experiments/R049/composites/E.png' if row['id']=='F07' else None})
    for path in [frozen,APP/'evidence/experiments/R049/reviews/astra-art.json',APP/'evidence/experiments/R049/checks/composition.json',APP/'evidence/experiments/R049/contracts/verified-metal-core-mask1254.png',APP/'evidence/experiments/R048/reviews/astra-final.json',APP/'action-timeline.json']:pin(path,'Frozenlocalproof orphaseauthority')
    for name,path in [('METHOD-used.md','METHOD.md'),('hold-before.json','runtime/generation-hold.json')]:shutil.copyfile(APP/path,BASE/'inputs'/name);pin(APP/path,'Currentcontextsnapshot')['copy']='inputs/'+name
    assert sum(v['layer_count'] for v in frames)==44 and sum(v['candidate_layer_count'] for v in frames)==37
    save(BASE/'inputs/source-index.json',{'source_commit':'f7fed927d49937305f68b0363c17cc5e7ee9346d','local_frozen_dependency':'R049-C001 notyetcommitted atpreregistration;hashbound, root singlewriter','frames':frames,'files':list(files.values()),'original_NW_layer_placements':44,'candidate_NW_layer_placements':37})
    save(BASE/'contracts/trial-v1.json',{'id':'R050-NW-ALL8-CONDITIONAL-OLD-CAP-POLICY','status':'FROZEN_TRIAL','method_used':'0.35','source_index_sha256':sha(BASE/'inputs/source-index.json'),'hypothesis':'Using eachphase ownretainedBODYcap withonlythe separatelyverifiedF07E orderexception can removebrightoverlaidcapdesign acrossNW8 without theR048F07intrusion ornewphasejoinloss.','inputs':list(files.values()),'frames':frames,'control':'OriginalR016-V002 NW8 independentlyreplayed, 44placements','candidate':'Eachownphase topoff;F07exactR049E, 37placements total. NoF07maskcloning ornewpixelretuning.','budgets':{'image_calls':0,'new_raws':0,'new_source_rasters':0,'reused_derived_R049_layers':2,'full_direction_policy_candidates':1,'candidate_logical_exposures':8,'expected_unique_contents':7,'retunes':0},'criteria':['ExistingAstra preflight everyuniquephase actualsource andfullsurvivingstack;F07localE insufficientalone','ControlallRGBA equalsoriginal;nonF07 equalexacttopoff;F07PNG equalR049E','Differences containedin eachphase topalpha orF07verifiedcore/socket/front overlap support;noelsechanges','Keeporiginal1254canvas,pivot,completeRIGHT/hand/sword/survivingxy;alllowerbodyrows850..1254 unchanged','F08bytecopyF01,8nonuniformexposures745ms;APNGexactdecode,softwarecycle separatelyobserved','Threebackgroundshoulder and512orderedfullbody review:hair/collarocclusion,sleevejoin,capfamily,F05retraction,F06→F07→F08 andwrap','Sharedpurpleedges/hand/bootunknowns preserved; owneracceptanceNOT_REVIEWED'], 'stop':['Any sourcehash/replay/supportviolation','Preflightphase unverified: no8framecandidate export','Any newhair/collar/sleevegap or unacceptable phaseornamentchange:retainfailure, noselective maskretune','Onepolicy reviewed; furtherchanges neednewtrial'],'not_claimed':['Physicallycorrect3Dclothdepth','Other7directions accepted','Live1xperceptualquality fromsoftwaretiming','Ownerartacceptance'], 'generation_hold':'Activeunchanged; existingLuna notinvoked andR043notretried','owner_review':{'status':'NOT_REVIEWED'},'next':'IfNWpolicy useful,integrate8direction64 diagnostic usingNE R047,NW R050,other6originals untilindependentphaseevidence; do notpromoteall64asaccepted.'})
    print(json.dumps({'status':'R050_NW8_PREREGISTERED','inputs':len(files),'control_placements':44,'candidate_placements':37,'candidate_layer_counts':[v['candidate_layer_count'] for v in frames],'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))

if __name__=='__main__':main()
