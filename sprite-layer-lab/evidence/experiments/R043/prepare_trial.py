"""Fixed reference1..3/masks/criteria, replacement reference4 representation."""
from pathlib import Path
import copy,difflib,hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];OLD=BASE.parent/'R042';JOBID='R043-SE-F02-VISIBLE-BLADE-A01'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert read(BASE/'reviews/astra-guide.json')['status']=='GUIDE_SELECTED_PENDING_EXACT_PREFLIGHT'
    prov=read(BASE/'checks/input-provenance.json')
    for folder,names in [('previews',['CONTROL-clearance-reading.png','CLEARED-clearance-reading.png','REINSERTED-clearance-reading.png','SLOT-clearance-reading.png']),('composites',['F02-no-blade-diagnostic1254.png','F02-original-blade-reinserted1254.png'])]:
        for n in names:
            src=OLD/folder/n;dst=BASE/folder/n;shutil.copyfile(src,dst);prov['sources'].append({'source':src.relative_to(APP).as_posix(),'copy':dst.relative_to(BASE).as_posix(),'sha256':sha(dst)})
    (BASE/'checks/input-provenance.json').write_bytes((json.dumps(prov,ensure_ascii=False,indent=2)+'\n').encode())
    old_prompt=(BASE/'inputs/CONTROL-R042-prompt.txt').read_text('utf-8');oldrole='Reference4 is a4x nearest-neighbor crop of the ORIGINAL F02 blade and protected guard for close reading of this pose\'s entry and outline. It is context, not a new output canvas.'
    newrole='Reference4 is a native1254x1254 transparent BLADE-ONLY GEOMETRY GUIDE in the SAME full-canvas coordinates. Keep its tip and complete slanted LOWER TERMINATION EDGE at the shown positions, including the small base part intentionally hidden by the original guard seam. It marks where this blade ENDS, not an invitation to extend a shank below that edge. The neutral gray surfaces and simple outline are input geometry only: redraw fine2D steel material from reference3, not diagnostic gray blocks. The guide was uniformly calibrated from this F02 projected blade to the visible target base/tip; do not transform the output art to force a fit.'
    assert old_prompt.count(oldrole)==1;prompt=old_prompt.replace(oldrole,newrole);assert prompt.replace(newrole,oldrole)==old_prompt
    job=BASE/'attempts'/JOBID;job.mkdir();(job/'prompt.txt').write_bytes(prompt.encode())
    packet=read(BASE/'inputs/CONTROL-R042-packet.snapshot.json');refs=[]
    for i,name in enumerate(['01-F02-coordinate-master1254.png','02-visible-blade-allowed-slot1254.png','03-steel-material-only32x.png','04-F02-blade-geometry-native1254.png']):
        path=BASE/'inputs'/name
        if i<3:assert sha(path)==sha(Path(packet['referenced_image_paths'][i]))
        refs.append({'path':str(path),'sha256':sha(path),'role':['OriginalF02coordinateandpose','Samevisibleallowedslot mask','Samesteelmaterialonlycrop','Fullcanvascalibratedneutralbladegeometry, no finalart'][i]})
    save(job/'tool-packet.json',{'prompt':prompt,'referenced_image_paths':[r['path'] for r in refs],'transparent_background':True})
    trial=copy.deepcopy(read(BASE/'inputs/R042-trial.snapshot.json'));trial.update(id='R043-REF4-GEOMETRY-v1',method_used='0.30',job_ids={'CANDIDATE':JOBID},hypothesis='Reference4fullcanvasgeometry with clearbaseend may improve sourcebasetermination versus R042magnifiedcontext',control='FrozenR042onecallsource, no freshcontrolgeneration; originalF02also retained',candidate='Onefreshisolatedbladeusingnewref4, samefirst3refs andcriteria',changed_factors=['Reference4image representation/magnification/context','Onlyreference4roleparagraph'],causal_scope='One reference-substitution policy bundle; not isolated contribution of magnification, context or contour. Persistent Luna role/unknown image backend; no seed, independence or generalrate claim.',guide={'source':'contracts/guide-calibration-v1.json','sha256':sha(BASE/'contracts/guide-calibration-v1.json'),'image':'inputs/04-F02-blade-geometry-native1254.png','sha256_image':refs[3]['sha256'],'input_only':True,'export_forbidden_hashes':read(BASE/'checks/guide-support.json')['forbidden_final_raster_hashes']},production_allowed=False,owner_acceptance='NOT_REVIEWED')
    trial['source_gate']['native_extent']='UnmodifiedR042v2: masks mapped tonativepixelcenters, every nativealpha>=40 checked beforecanonicalmapping; bothgatesrequired'
    save(BASE/'contracts/trial-v1.json',trial)
    save(job/'inputs.json',{'job_id':JOBID,'trial_sha256':sha(BASE/'contracts/trial-v1.json'),'references':refs,'raw_destination':str(job/'raw.png'),'requested_model':'gpt-6-luna','backing_image_model':None,'requested_canvas_prompt_only':[1254,1254],'one_call':True,'retry':False})
    (BASE/'checks/prompt-ref4-only.diff').write_text(''.join(difflib.unified_diff(old_prompt.splitlines(True),prompt.splitlines(True),fromfile='R042literalprompt',tofile='R043literalprompt')),encoding='utf-8')
    save(BASE/'checks/controlled-difference.json',{'status':'ONLY_REF4_POLICY_BUNDLE_CHANGED','first3_reference_bytes_equal':True,'all_non_ref4_prompt_bytes_equal':True,'slot_and_body_and_root_masks_equal':all(sha(BASE/'inputs'/n)==sha(OLD/'inputs'/n) for n in ['replacement-slot1254.png','visible-body-protection1254.png','deliberate-root-occlusion1254.png']),'source_gate_limits_equal':{'base':8,'tip':10,'alpha':40},'historical_control_calls':1,'new_candidate_call_budget':1,'new_calls_so_far':0,'not_claimed':'Independentseeds or isolatedcausalreasonor broadqualityrate'})
    print(json.dumps({'status':'R043_LITERAL_PACKET_READY','new_calls':0,'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))
if __name__=='__main__':main()
