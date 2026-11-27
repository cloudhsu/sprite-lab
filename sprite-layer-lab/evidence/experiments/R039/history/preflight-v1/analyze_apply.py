"""Inspect one raw, then apply only predeclared RGB and recompose real layers."""
from pathlib import Path
import copy,hashlib,importlib.util,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from material_core import fixed_canvas,replace_material
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    contract=read(BASE/'contracts/trial-v1.json');job=BASE/'attempts'/contract['job_ids']['CANDIDATE'];raw_path=job/'raw.png'
    exact=read(BASE/'checks/CANDIDATE-full-artifact-path.json');selected=read(job/'selected-execution-evidence.json')
    assert selected['actual_image_calls']==1 and exact['raw_sha256']==sha(raw_path) and exact['original_and_raw_bytes_equal']
    original=Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA');base=Image.open(BASE/'inputs/ORIGINAL-outside-repair1254.png').convert('RGBA')
    raw=Image.open(raw_path);mask=Image.open(BASE/'inputs/interior-mask1254.png').convert('L');m=np.array(mask)==255;source=np.array(original)
    raw_info={'source_sha256':sha(raw_path),'native_mode':raw.mode,'actual_canvas':list(raw.size),'requested_canvas_prompt_only':[1254,1254],
        'alpha_channel_present':'A' in raw.getbands(),'raw_pixels_mutated':False,'source_mask_pixels':1988,'model_image_calls':1,'backing_image_model':None}
    if 'A' not in raw.getbands() or raw.getchannel('A').getextrema()[0]!=0:
        save(BASE/'checks/raw-source-report.json',raw_info);save(BASE/'checks/application-rejection.json',{'status':'REJECTED_RAW_TRANSPARENCY','image_calls':1,'automatic_retry':False});print('R039_REJECTED_RAW_TRANSPARENCY');return
    try:sampled=np.array(fixed_canvas(raw))
    except ValueError as error:
        save(BASE/'checks/raw-source-report.json',raw_info);save(BASE/'checks/application-rejection.json',{'status':'REJECTED_DIMENSION','reason':str(error),'image_calls':1,'automatic_retry':False});print('R039_REJECTED_DIMENSION');return
    raw_info.update(native_alpha_range=list(raw.getchannel('A').getextrema()),raw_outside_mask_RGBA_changed_pixels=int(np.any(sampled!=source,axis=2)[~m].sum()),
        raw_all_alpha_changed_pixels=int(np.count_nonzero(sampled[:,:,3]!=source[:,:,3])),candidate_mask_min_alpha=int(sampled[m,3].min()),
        raw_fidelity_scope='Fullraw outsideedits recorded separately; appliedscope protection does not imply rawobeyedfullpreservation')
    save(BASE/'checks/raw-source-report.json',raw_info)
    for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        bg=Image.new('RGBA',raw.size,color);bg.alpha_composite(raw.convert('RGBA'));bg.save(BASE/'previews'/('raw-native-'+label+'.png'))
    old=read(BASE/'inputs/F02-original-recipe.snapshot.json');other=[Image.open(APP/l['source']).convert('RGBA') for l in old['layers'][1:]]
    try:edited,patch,report=replace_material(original,base,raw,mask,other,180)
    except ValueError as error:
        save(BASE/'checks/application-rejection.json',{'status':'REJECTED_PREDECLARED_MATERIAL_SUPPORT','reason':str(error),'image_calls':1,'automatic_retry':False,'mask_unchanged':True});print('R039_REJECTED_MATERIAL_SUPPORT');return
    edited_path=BASE/'layers/ORIGINAL-outside-repair-MATERIAL-RGB1254.png';edited.save(edited_path);patch.save(BASE/'layers/material-RGB-viewing-plane1254.png')
    recipe=copy.deepcopy(old);before_unscoped=recipe.pop('unscoped_source_layers',None)
    if before_unscoped:recipe['unscoped_parent_sources_before_material']=before_unscoped
    recipe.update(id='R039-CANDIDATE-F02',version='R039-CANDIDATE',diagnostic_only=True,production_composite_allowed=False,owner_acceptance='NOT_REVIEWED')
    recipe['layers'][0].update(source=edited_path.relative_to(APP).as_posix(),sha256=sha(edited_path),role='FORMAL_AI_PATCH')
    recipe['material_operator']={'type':'MASKED_RGB_REPLACE_ORIGINAL_ALPHA','mask':contract['mask'],'raw':raw_path.relative_to(APP).as_posix(),'raw_sha256':sha(raw_path),
        'native_canvas':list(raw.size),'sampling':'Wholecanvas1254NEAREST, no bboxfit','original_base_sha256':sha(BASE/'inputs/ORIGINAL-outside-repair1254.png'),
        'full_parent_sources_retained':True,'standalone_patch_not_normal_alpha_over':True,
        'unscoped_xray':'Oldbeforematerial parents retained but not presented as newlystyledfullcomponents; actualsixscopedlayers available'}
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    final,log=compose_locked(recipe,APP);a=np.array(final)
    assert np.array_equal(a[:,:,3],source[:,:,3]) and np.array_equal(a[~m],source[~m])
    final_path=BASE/'composites/F02-CANDIDATE.png';final.save(final_path);save(BASE/'composites/F02-CANDIDATE.json',recipe)
    again,_=compose_locked(recipe,APP);assert np.array_equal(a,np.array(again))
    changed=np.any(a!=source,axis=2);Image.fromarray((changed*255).astype('uint8')).save(BASE/'checks/applied-RGB-difference1254.png')
    report.update(status='PASS_MECHANICAL_ONLY',actual_changed_pixels=int(changed.sum()),mask_pixels=1988,alpha_changed_pixels=0,outside_mask_RGBA_changed_pixels=0,
        original_source_to_candidate={'canvas':[1254,1254],'pivot':recipe['pivot']},recipe_replay_changed_pixels=0,raw_outside_mask_changed_pixels=raw_info['raw_outside_mask_RGBA_changed_pixels'],
        guide_RGB_reads=log['guide_raster_reads'],initial_canvas_rgba=log['initial_canvas_rgba'],new_formal_frames=0,art_review='PENDING')
    save(BASE/'checks/application.json',report);save(BASE/'checks/candidate-raster-reads.json',log)
    frames={'CONTROL':[original,Image.open(BASE/'inputs/F03-B-style-context1254.png').convert('RGBA'),Image.open(BASE/'inputs/F04-common1254.png').convert('RGBA')],
        'CANDIDATE':[final,Image.open(BASE/'inputs/F03-B-style-context1254.png').convert('RGBA'),Image.open(BASE/'inputs/F04-common1254.png').convert('RGBA')]}
    spec=importlib.util.spec_from_file_location('r038_apng_for_r039',BASE.parent/'R038/build_clips.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.BASE=BASE
    animations=[];font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20)
    for group,images in frames.items():animations.append(module.apng(BASE/'previews'/(group+'-three-once.apng'),images,[90,140,65]))
    crop=(510,315,625,555);board=Image.new('RGBA',(760,840),'#007f7f');draw=ImageDraw.Draw(board)
    for i,(name,im) in enumerate([('原F02材質',original),('只換內區RGB候選',final)]):
        bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);board.alpha_composite(bg.crop(crop).resize((345,720),Image.Resampling.NEAREST),(20+i*380,70));draw.text((20+i*380,20),name,font=font,fill='white')
    board.save(BASE/'previews/blade-material-fixed-crop.png')
    for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        bg=Image.new('RGBA',final.size,color);bg.alpha_composite(final);bg.save(BASE/'previews'/('candidate-native-'+label+'.png'))
        contact=Image.new('RGBA',(1560,1180),color);draw=ImageDraw.Draw(contact);fg='#183e44' if label=='light' else 'white'
        for j,(group,images) in enumerate(frames.items()):
            draw.text((12,j*590+12),'原刀身／共用後兩格' if j==0 else '僅F02內材質／共用後兩格',font=font,fill=fg)
            for i,im in enumerate(images):
                tile=Image.new('RGBA',(512,512),color);tile.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST));contact.alpha_composite(tile,(i*520,j*590+60))
        contact.save(BASE/'previews'/('ordered-three-'+label+'.png'))
    save(BASE/'checks/diagnostic-clips.json',{'status':'PASS_EXACT_DECODE_AND_TIMING','files':animations,'groups':2,'source_phases':3,'same_F03B_and_F04':True,
        'durations_ms':[90,140,65],'formal_direction_animations':0,'image_calls':1,'review_modality':'Usercanplayonepass; AIorderedstillsnotdirect1xunlessobserved'})
    print(json.dumps({'status':'R039_FIXED_MATERIAL_APPLIED','changed_pixels':report['actual_changed_pixels'],'outside_mask':0,'alpha_changes':0,'raw_outside_changes':raw_info['raw_outside_mask_RGBA_changed_pixels'],'art_review':'PENDING'}))


if __name__=='__main__':main()
