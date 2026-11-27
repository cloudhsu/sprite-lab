"""Lock actual observed interior, exact references and one-call material packet."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    source=Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA');style=Image.open(BASE/'inputs/F03-B-style-context1254.png').convert('RGBA')
    vertices=[(570,361),(576,369),(567,502),(560,514),(553,506),(564,371)];box=[554,320,562,333]
    obs={'source':'Actual existing /root/astra_art_review unmarkedsource response;root transcription','canvas':[1254,1254],
        'F02_sha256':sha(BASE/'inputs/F02-original1254.png'),'F03B_sha256':sha(BASE/'inputs/F03-B-style-context1254.png'),
        'edit_polygon_native':vertices,'fill_convention':'Pillowpolygon integerindices inclusiveboundary','expected_mask_pixels':1988,'expected_source_alpha_range':[241,254],
        'source_evidence':'Blade center bright/darkfaces; upperend below narrowingtip, lowerend aboveguard; outerink/hair/guard/grip excluded',
        'style_crop_half_open':box,'style_crop_native_size':[8,13],'style_crop_role':'Two-tone steel color/value separation only; not blade width/outline/pose',
        'expected_other_five_layer_alpha_max':0,'generation_approved':False}
    save(BASE/'reviews/astra-source-regions.json',obs)
    save(BASE/'checks/source-observation-lock.json',{'status':'LOCKED_BEFORE_CANDIDATE','sha256':sha(BASE/'reviews/astra-source-regions.json'),'recorded_at_utc':datetime.now(timezone.utc).isoformat()})
    mask=Image.new('L',source.size);ImageDraw.Draw(mask).polygon(vertices,fill=255);mask.save(BASE/'inputs/interior-mask1254.png');m=np.array(mask)==255
    a=np.array(source);assert int(m.sum())==1988 and [int(a[m,3].min()),int(a[m,3].max())]==[241,254]
    recipe=read(BASE/'inputs/F02-original-recipe.snapshot.json');base=Image.open(BASE/'inputs/ORIGINAL-outside-repair1254.png').convert('RGBA')
    assert np.array_equal(np.array(base)[m],a[m])
    alphas=[]
    for layer in recipe['layers'][1:]:
        path=APP/layer['source'];assert sha(path)==layer['sha256'];maximum=int(np.array(Image.open(path).convert('RGBA'))[m,3].max());assert maximum==0
        alphas.append({'id':layer['id'],'source':layer['source'],'sha256':sha(path),'max_alpha_in_mask':maximum})
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    replay,log=compose_locked(recipe,APP);assert np.array_equal(np.array(replay),a) and log['guide_raster_reads']==0
    shutil.copyfile(BASE/'inputs/F02-original1254.png',BASE/'inputs/01-edit-source1254.png')
    mask.convert('RGBA').save(BASE/'inputs/02-white-edit-mask1254.png')
    style.crop(box).save(BASE/'inputs/style-material-native8x13.png')
    style.crop(box).resize((256,416),Image.Resampling.NEAREST).save(BASE/'inputs/03-material-only-32x.png')
    source.crop((500,320,620,590)).resize((360,810),Image.Resampling.NEAREST).save(BASE/'inputs/04-original-F02-blade-context-3x.png')
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20);preview=Image.new('RGBA',(660,900),'#eef2ef');d=ImageDraw.Draw(preview)
    crop=(510,315,625,555);bg=Image.new('RGBA',source.size,'#007f7f');bg.alpha_composite(source);zoom=bg.crop(crop).resize((460,960),Image.Resampling.NEAREST)
    preview=Image.new('RGBA',(1000,1100),'#eef2ef');d=ImageDraw.Draw(preview);preview.alpha_composite(zoom,(20,70))
    outline=bg.copy();od=ImageDraw.Draw(outline);od.line(vertices+[vertices[0]],fill='#ffe851',width=1);preview.alpha_composite(outline.crop(crop).resize((460,960),Image.Resampling.NEAREST),(510,70))
    d.text((20,20),'原刀身／固定同窗4×',font=font,fill='#183e44');d.text((510,20),'預先標定內區／非新輪廓',font=font,fill='#183e44')
    preview.save(BASE/'previews/source-interior-mask-reading.png')
    save(BASE/'checks/mask-source-proof.json',{'status':'PASS_PRECALL_VISIBLE_INTERIOR_ONLY','mask_sha256':sha(BASE/'inputs/interior-mask1254.png'),'mask_pixels':1988,
        'source_alpha_range':[241,254],'source_alpha_min_required':180,'candidate_sampled_alpha_min_required':180,'original_base_equals_final_in_mask':True,
        'other_layers':alphas,'original_recipe_replay_changed_pixels':0,'guide_RGB_reads':0,'no_border_tip_guard_grip_change_allowed':True,
        'protected_RGBA_outside_mask':'All','protected_alpha':'Allcanvas','complete_source_lineage_retained':'Original recipe/source_cells/fullRIGHT remain frozen; hidden handle not reconstructed',
        'tool_selection':'Reuse compose_locked for freshcanvas export. Existing alpha-over/rectRGBAreplace does not preservealpha with maskedRGB; round-scoped material_core adds only that operator, not a new sharedframework.'})
    jobid='R039-SE-F02-BLADE-MATERIAL-A01';job=BASE/'attempts'/jobid;job.mkdir()
    prompt='''Edit reference image1 as the fixed coordinate master. Return the ENTIRE 1254x1254 canvas as a transparent RGBA PNG in the same position and scale. This is a narrowly scoped STEEL-MATERIAL edit on the existing F02 sword, not a new pose or new character.

Only revise the visible blade INTERIOR inside the white polygon in reference2. Reference2 is an instruction mask, NOT art to copy: white means editable, black means protected. Keep the original blade tip, full blade length, outer silhouette, outside ink, crossguard, handle, gripping hand, wrist, arm, hair, armor, body, legs and all transparency unchanged. Do not add a border around the polygon. Do not repaint the character.

Reference3 is a 32x nearest-neighbor enlargement of a real 8x13 steel-material crop from the adjacent F03 frame. Use its light silver and cool gray two-tone cel-shading separation as a material example ONLY. It contains no pose, blade-width, outline or anatomy authority. Keep F02 orientation and geometry from reference1. Reference4 enlarges the ORIGINAL F02 blade/guard context to clarify its own orientation and protected edges; do not copy the F03 angle.

Maintain clear, coherent steel values with two principal flat shaded faces and a readable transition. Avoid painterly gradients, new texture, bevel geometry, glow, lighting effects, extra steel edges or marks. Make the new inner material read continuously into the unchanged material at both polygon ends; avoid a rectangular or polygonal color band. Preserve neutral lighting. The original character remains the same white-haired swordsman in navy clothes, gray armor, brown belt and dark boots.

Output exactly one full-canvas image. No text, labels, mask colors, diagrams, additional objects, reframing, fitting to an object bounding box, resizing individual parts, or changes outside the marked blade interior.'''
    (job/'prompt.txt').write_bytes(prompt.encode())
    refs=[]
    for name,role in [('01-edit-source1254.png','Whole originalF02coordinate master'),('02-white-edit-mask1254.png','Samecoordinate binary editable interior only'),('03-material-only-32x.png','RealF03steel8x13crop nearest32x, materialonly'),('04-original-F02-blade-context-3x.png','OriginalF02sameposecontext crop nearest3x')]:
        path=BASE/'inputs'/name;refs.append({'path':str(path),'sha256':sha(path),'role':role})
    save(job/'tool-packet.json',{'prompt':prompt,'referenced_image_paths':[r['path'] for r in refs],'transparent_background':True})
    contract={'id':'R039-F02-BLADE-MATERIAL-v1','status':'FROZEN_TRIAL','method_used':'0.27','lab':'layer','action':'atk01','direction':'SE','frame':'F02',
        'job_ids':{'CANDIDATE':jobid},'hypothesis':'Changing only visibleblade interior shading toward the clearF03material may reduce sharedmaterial discontinuity while preserving source geometry',
        'control':'Unchanged originalF02, no fresh controlgeneration','candidate':'One fresh modelraw used only as RGBprovider inside prelocked1988pixelinterior; alloriginalalpha/exterior preserved',
        'fixed_inputs':read(BASE/'checks/source-copies.json')['sources'],'changed_factor':'MaterialRGB inside fixedinterior mask only; no outline/alpha/pose/hand/registration/timing changes',
        'budgets':{'total_image_calls':1,'per_job':1,'automatic_retry':0},'requested_canvas_prompt_only':[1254,1254],'explicit_size_tool_parameter_available':False,
        'returned_mapping':'Square fullcanvas to1254NEAREST only, pixelcenter inverse; nonsquare stop, no bboxfit',
        'mask':{'path':'evidence/experiments/R039/inputs/interior-mask1254.png','sha256':sha(BASE/'inputs/interior-mask1254.png'),'pixels':1988,'polygon':vertices},
        'alpha_policy':{'source_minimum_in_mask':180,'candidate_minimum_in_mask':180,'derived_final_alpha':'Originalexactallcanvas','no_candidate_alpha_normalization':True},
        'operator':'Change maskRGB in originalvisiblebase layer; originalalpha; recompose originalsixlayers on newtransparentcanvas; standalonepatch is viewingplane not naivealphaover',
        'criteria':{'mechanical':['Originalreplay0','Otherfive alpha0inmask','FinaloutsideRGBAexact','Finalalphaexact','OnlymodelRGBinmask','No guideRGB','Raw/provenance retained'],
            'raw_fidelity':'Record rawoutside-mask andrawalpha differences separately; appliedscope protection does not imply fullraw obedience',
            'visual':['Two principal steel valuefaces readable','No newpolyendbands/seams','No geometry/outline improvement inferred','F02→sameF03B→sameF04bothgroups same90/140/65ms','SequentialAIstills vsdirect1xperception distinguished'],
            'adoption':'Localmaterialdiagnostic only; no formalasset or oldgeometry/chirality acceptance'},
        'stop':['Insufficientcandidatealpha inmask => rejectapplication, do not shrinkmask/retry','Provenance/dimension/source mismatch => stop','Anyderivedoutside/alpha change => rejectimplementation','Newbands/stylefailure => retainfailure; no extrapolation to8directions'],
        'observability':'Source blade outline/width/tip/guard/grip remain exactlyold. CompleteoldparentRIGHTandlineage retained, hidden handle not invented.',
        'Luna':'Existing session01a1ec7e-b958-7c41-a61c-63f19eba1669 requestedgpt-6-luna; backingimagemodelUNKNOWN','Astra':'Existing /root/astra_art_review',
        'production_allowed':False,'owner_acceptance':'NOT_REVIEWED','journal':'Combine actualmaterialresult withR038temporalmethod inL045 if meaningful; no futureoutcome asserted'}
    save(BASE/'contracts/trial-v1.json',contract)
    save(job/'inputs.json',{'job_id':jobid,'trial_sha256':sha(BASE/'contracts/trial-v1.json'),'references':refs,'raw_destination':str(job/'raw.png'),
        'requested_model':'gpt-6-luna','backing_image_model':None,'requested_canvas_prompt_only':[1254,1254],'one_call':True,'retry':False})
    print(json.dumps({'status':'R039_MASK_REFS_PROMPT_LOCKED','mask_pixels':1988,'planned_calls':1,'actual_calls':0,'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))


if __name__=='__main__':main()
