"""Predeclare one zero-generation full-body diagnostic from frozen parents."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    for name in ['inputs','contracts','checks','reviews','layers','composites','previews']:(BASE/name).mkdir()
    parent=BASE.parent/'R036';old=BASE.parent/'R016';folder='evidence/experiments/R016/formal-layers/R016-SE-V003/F03/'
    copies=[
        (folder+'BODY-old-pauldron-cleared-1254.png','BODY-cleared1254.png'),
        (folder+'SHOULDER-SOCKET-below-sleeve-1254.png','SOCKET1254.png'),
        (folder+'NEW-PAULDRON-above-sleeve-1254.png','PAULDRON1254.png'),
        ('evidence/experiments/R015/formal-layers/R015-SE-V007/F03/RIGHT-front-mask512.png','front-policy512.png'),
        ('evidence/experiments/R015/formal-layers/R015-SE-V007/pipeline-snapshots/compose_direction.py','old-compose.snapshot.py'),
        ('evidence/experiments/R015/contracts/registration-SE.json','body-registration.snapshot.json'),
        ('evidence/experiments/R015/guides/SE/F03/landmarks.json','old-guide-landmarks.snapshot.json'),
        ('evidence/experiments/R015/model/camera.json','old-camera.snapshot.json'),
        ('evidence/experiments/R016/composites/R016-V002/SE-F03.json','old-export-recipe.snapshot.json'),
        ('evidence/experiments/R031/contracts/trial-v1.json','parent-arm-contract.snapshot.json'),
        ('evidence/experiments/R036/inputs/source-arm-canonical1024.png','complete-arm1024.png'),
        ('evidence/experiments/R036/inputs/source-weapon-canonical1024.png','complete-weapon1024.png'),
        ('evidence/experiments/R036/inputs/source-whole-hand-front1024.png','control-right-scene1024.png'),
        ('evidence/experiments/R036/previews/B-window-replacement-diagnostic1024.png','candidate-right-scene1024.png'),
        ('evidence/experiments/R036/previews/B-fixed-window96.png','candidate-contact96.png'),
        ('evidence/experiments/R036/checkpoints/C001/inventory.json','R036-C001.snapshot.json'),
        ('evidence/experiments/R036/outcome.json','R036-outcome.snapshot.json'),
        ('METHOD.md','METHOD-used.snapshot.md'),('runtime/generation-hold.json','hold-before.json')]
    records=[]
    for source,name in copies:
        src=APP/source;dst=BASE/'inputs'/name;shutil.copyfile(src,dst)
        records.append({'source':source,'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst)})
    points=read(BASE/'inputs/old-guide-landmarks.snapshot.json')['projected_joints'];targets=read(BASE/'inputs/parent-arm-contract.snapshot.json')['geometry']['target_points']
    mappings=[]
    for name in ['Rshoulder','Relbow','guard','tip','pommel']:
        guide=np.array(points[name])*2;target=np.array(targets[name]);delta=float(np.max(np.abs(guide-target)))
        assert delta<=0.005001,(name,guide,target)
        mappings.append({'point':name,'old512_times2':guide.tolist(),'new1024_target':target.tolist(),'max_abs_rounding_error':delta})
    recipe=read(BASE/'inputs/old-export-recipe.snapshot.json');assert recipe['canvas']==[1254,1254]
    reg=recipe['source_cells']['BODY'];assert abs(reg['uniform_scale']-1254/512)<1e-12
    assert reg['path']=='evidence/experiments/R015/formal-layers/R015-SE-V007/F03/BODY-registered512.png'
    assert read(BASE/'inputs/old-guide-landmarks.snapshot.json')['pivot']==recipe['pivot']
    arm=Image.open(BASE/'inputs/complete-arm1024.png').convert('RGBA');weapon=Image.open(BASE/'inputs/complete-weapon1024.png').convert('RGBA')
    baseline=weapon.copy();baseline.alpha_composite(arm)
    assert np.array_equal(np.array(baseline),np.array(Image.open(BASE/'inputs/control-right-scene1024.png').convert('RGBA')))
    before=np.array(baseline);after=np.array(Image.open(BASE/'inputs/candidate-right-scene1024.png').convert('RGBA'))
    roi=np.zeros(before.shape[:2],bool);roi[304:400,432:528]=True
    assert np.array_equal(before[~roi],after[~roi])
    assert np.array_equal(after[304:400,432:528],np.array(Image.open(BASE/'inputs/candidate-contact96.png').convert('RGBA')))
    save(BASE/'checks/input-coordinate-proof.json',{'status':'PASS_COMMON_COORDINATES_NOT_ANATOMY','guide_point_crosscheck':mappings,
        'body1254_export_scale':1254/512,'new_parts1024_to1254_scale':1254/1024,'old_registered_body_unchanged':reg,
        'old_R016_final_not_used_as_background':True,'old_ORIGINAL_outside_repair_NOT_USED':True,
        'complete_parent_arm_and_weapon_retained':True,'control_equals_weapon_then_complete_arm_RGBA':True,
        'candidate_diff_only_fixed_contact_window':True,'source_body_registration_is_old_graphic_proxy_not_bone_validation':True,
        'projection_does_not_certify_source_art_anatomy':True,'body_and_candidate_observation_verdicts_unchanged':True})
    contract={'id':'R037-SE-F03-FULLBODY-CONTACT-DIAGNOSTIC-v1','status':'FROZEN_DIAGNOSTIC_CONTRACT','created_at_utc':datetime.now(timezone.utc).isoformat(),
        'lab':'layer','method_used':'0.26','action':'atk01','direction':'SE','frame':'F03','image_call_budget':0,'retry':0,
        'question':'Does replacing only the fixed R036-B contact window introduce defects distinct from shared body/arm/shoulder assembly?',
        'groups':{'CONTROL':'Complete frozen R031A arm and R029B weapon, original whole-hand-front contact','CANDIDATE':'Same exact parents/body/socket/cap/order with R036B96contact window replacing only same ROI'},
        'changed_factor':'Fixed96contact RGBA window only; no source scaling/translation fitting or mask differences between groups',
        'fixed_inputs':records,'canvas':[1254,1254],'pivot':recipe['pivot'],'phase_duration_ms':140,'timing_scope':'SingleF03 diagnostic; no animation or world displacement',
        'composition':{'right_scene':'Original complete weapon then arm in1024; candidate exact window only; NNwholecanvas1254',
            'depth_mask':'Reuse existing R015SEF03 front-policy512, NN1254. Old stylized nearest-surface/shoulder override policy; not certified on newarm.',
            'layers':['RIGHT-back','BODY-cleared','SOCKET-below-sleeve','RIGHT-front','PAULDRON-above-sleeve'],
            'clean_canvas':True,'guide_RGB_inputs':0,'whole_parent_sources_retained':True,
            'unknowns':'Oldvisibility can misclassify new source contours; cannot treat source identity or exact split as anatomy pass'},
        'criteria':{'mechanical':['sourcehashmatch','right split byte-exact reassembly','freshRGBAcanvas no originalfinal','candidate-control diff contained in fixedwindow mapped raster support','all sharedlayer bytes identical','exact rerender output'],
            'visual':['shoulder cap to navy upperarm continuity at1254 and512gameplaypreview','upperarm-elbow-forearm readable connection','forearm-to-grip continuity','blade continuity to tip','unexpected body/hair occlusion','three-background matte inspection'],
            'classification':'Both show same shoulder fault=>sharedassembly defect; candidate-only contact fault=>localwindow defect; unobservable=>UNKNOWN',
            'production_permission':False,'parent_proportion':'UNKNOWN unchanged','internal_grasp_axis':'UNKNOWN unchanged','owner_acceptance':'NOT_REVIEWED'},
        'display':{'native':1254,'gameplay_preview':512,'magnified_crop':'same fixed canonical rectangle forboth; no bboxfit','opacity_preview':'read-side only optional'},
        'stops':['Any sourcehash/mapping mismatch=>stop beforecompose','Any mechanical leak outside mappedwindow=>reject implementation and retain evidence','Visualdefect=>retainFAIL; no automaticartrepair/generation','Do not extend to63otherframes on this diagnostic alone']}
    save(BASE/'contracts/trial-v1.json',contract)
    print(json.dumps({'status':'R037_INPUTS_AND_DIAGNOSTIC_CONTRACT_READY','source_files':len(records),'coordinate_points':len(mappings),'image_calls':0}))


if __name__=='__main__':main()
