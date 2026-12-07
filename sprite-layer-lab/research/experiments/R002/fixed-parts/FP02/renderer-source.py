"""Bounded NW fixed-part experiment. All artwork comes from retained Luna PNGs.

No new hand is painted. Native source pixels are masked into modules, calibrated
once per module, then only rigidly rotated/translated per pose. This is a 2D
plane study, not a claim of 3D foreshortening or other-view validity.
"""
from pathlib import Path
import json,hashlib,math,importlib.util
from datetime import datetime,timezone
import numpy as np
from PIL import Image,ImageDraw,ImageChops,ImageFont

root=Path(__file__).resolve().parent;project=root.parents[2]
variant='R002-FP02';assets=root/'fixed-parts/FP02';assets.mkdir(parents=True,exist_ok=False)
out=root/'composites'/variant;out.mkdir(exist_ok=False)
preview=root/'previews'/variant;preview.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
def url(path):return '../'+path.relative_to(project).as_posix()
def norm(v):return math.hypot(*v)
def unit(v):n=norm(v);return np.asarray(v,dtype=float)/n
def angle(v):return math.degrees(math.atan2(v[1],v[0]))
def rotation(deg):a=math.radians(deg);return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
source_path=root/'attempts/R002-NW-K02-ARM-A01/raw.png'
source=Image.open(source_path).convert('RGBA');assert source.size==(1254,1254)
body_path=project/'evidence/experiments/R001/layers/R001-BODY-A01.png'
body=Image.open(body_path).convert('RGBA')
native={'S':np.array([1148.,470.]),'E':np.array([1020.,670.]),'W':np.array([815.,780.]),'B':np.array([656.,764.]),'TIP':np.array([45.,610.]),'GUARD':np.array([674.,773.]),'POMMEL':np.array([855.,855.])}
upper_len=186.;fore_len=143.;blade_len=430.;hand_scale=.60
fore_native=native['W']-native['E'];blade_native=native['TIP']-native['B'];d_fore=unit(fore_native);d_blade=unit(blade_native)
hilt_direction=unit(native['POMMEL']-native['GUARD']);native_blade_on_hilt=-hilt_direction
fore_native_deg=angle(fore_native);blade_on_hand_deg=angle(native_blade_on_hilt)
wrist_blade_offset=(blade_on_hand_deg-fore_native_deg+180)%360-180
yy,xx=np.mgrid[0:1254,0:1254];xy=np.stack([xx,yy],axis=-1)
def polygon(points):
    mask=Image.new('L',(1254,1254),0);ImageDraw.Draw(mask).polygon(points,fill=255);return np.asarray(mask)>0
upper_domain=polygon([(950,620),(1045,420),(1230,420),(1230,750),(1010,800),(945,705)])
upper_side=np.sum((xy-native['E'])*d_fore,axis=-1)<=25
fore_domain=polygon([(775,725),(985,620),(1055,700),(1040,805),(815,840),(775,795)])
fore_wrist=np.sum((xy-native['W'])*(-d_fore),axis=-1)>=-16
hand_domain=polygon([(610,675),(910,675),(910,900),(610,900)])
hand_wrist=np.sum((xy-native['W'])*(-d_fore),axis=-1)<=16
blade_projection=np.sum((xy-native['B'])*d_blade,axis=-1)
guard_polygon=polygon([(615,839),(646,855),(716,700),(685,686)])
hand_blade=(blade_projection<=0)|guard_polygon
blade_normal=np.array([-d_blade[1],d_blade[0]])
blade_width=np.abs(np.sum((xy-native['B'])*blade_normal,axis=-1))<=35
masks={'UPPER':upper_domain&upper_side,'FOREARM':fore_domain&fore_wrist,'HAND_GRIP_GUARD':hand_domain&hand_wrist&hand_blade,'BLADE':(blade_projection>=-6)&(blade_projection<=norm(blade_native)+12)&blade_width}
# FP02: retain native pixels around a small common elbow cap; trim sleeve
# corners beyond the joint instead of letting them rotate as rigid triangles.
# This changes masks only. Bone anchors, hand, blade, poses and scales stay fixed.
elbow_distance=np.linalg.norm(xy-native['E'],axis=-1)
elbow_cap=elbow_distance<=42
upper_axis=unit(native['E']-native['S'])
upper_plane=np.sum((xy-native['E'])*upper_axis,axis=-1)<=0
fore_plane=np.sum((xy-native['E'])*d_fore,axis=-1)>=0
masks['UPPER']=(upper_domain&upper_plane)|elbow_cap
masks['FOREARM']=(fore_domain&fore_wrist&fore_plane)|elbow_cap
parts={}
for name,mask_array in masks.items():
    mask=Image.fromarray(np.where(mask_array,255,0).astype('uint8'),'L');mask_path=assets/f'{name}-mask.png';mask.save(mask_path)
    part=source.copy();part.putalpha(ImageChops.multiply(part.getchannel('A'),mask));part_path=assets/f'{name}.png';part.save(part_path)
    parts[name]={'image':part,'path':part_path,'sha256':sha(part_path),'mask_path':mask_path,'mask_sha256':sha(mask_path)}

pose_definitions=[('F01','起手／右臂在胸前遠側',110.,-65.,100),('F02','蓄勢／劍尖上舉',100.,-95.,90),('F03','加速／向左上揮出',95.,-125.,70),('F04','主斬／向左側通過',105.,-165.,65),('F05','隨揮／劍向左下',110.,150.,90),('F06','隨揮末端',115.,135.,120),('F07','回收',105.,-160.,100),('F08','回到起手前',100.,-95.,110)]
world_shoulder=np.array([650.,340.]);world_pivot=np.array([515.,1175.])
def pose_layers(up_deg,blade_deg):
    fore_deg=blade_deg-wrist_blade_offset
    while fore_deg>180:fore_deg-=360
    while fore_deg<-180:fore_deg+=360
    e=world_shoulder+upper_len*unit([math.cos(math.radians(up_deg)),math.sin(math.radians(up_deg))])
    w=e+fore_len*unit([math.cos(math.radians(fore_deg)),math.sin(math.radians(fore_deg))])
    hand_rotation=fore_deg-fore_native_deg
    b=w+hand_scale*rotation(hand_rotation)@(native['B']-native['W'])
    tip=b+blade_len*unit([math.cos(math.radians(blade_deg)),math.sin(math.radians(blade_deg))])
    elbow_flex=abs((fore_deg-up_deg+180)%360-180)
    assert elbow_flex<150.0
    return {'S':world_shoulder.copy(),'E':e,'W':w,'B':b,'TIP':tip,'elbow_flex':elbow_flex,'upper_deg':up_deg,'fore_deg':fore_deg,'blade_deg':blade_deg,'transforms':[
      ('UPPER',native['S'],world_shoulder,upper_len/norm(native['E']-native['S']),up_deg-angle(native['E']-native['S'])),
      ('FOREARM',native['E'],e,fore_len/norm(fore_native),fore_deg-fore_native_deg),
      ('BLADE',native['B'],b,blade_len/norm(blade_native),blade_deg-angle(blade_native)),
      ('HAND_GRIP_GUARD',native['W'],w,hand_scale,hand_rotation)]}
poses=[pose_layers(up,blade) for _,_,up,blade,_ in pose_definitions]
# Use the existing shared extent planner for one common cell; all actual layers
# are additionally checked after rendering. These are declared rig points and
# measured body silhouette, not automated anatomical image observations.
body_box=body.getchannel('A').point(lambda x:255 if x>=128 else 0).getbbox()
extent_rows=[]
for pose in poses:
    pts=np.array([pose[key] for key in ['S','E','W','B','TIP']]+[[body_box[0],body_box[1]],[body_box[2],body_box[3]]])
    lo=pts.min(axis=0)-70;hi=pts.max(axis=0)+70
    extent_rows.append({'left':max(0,float(world_pivot[0]-lo[0])),'right':max(0,float(hi[0]-world_pivot[0])),'up':max(0,float(world_pivot[1]-lo[1])),'down':max(0,float(hi[1]-world_pivot[1]))})
planner_path=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_cell_from_extent.py')
spec=importlib.util.spec_from_file_location('extent_planner',planner_path);planner=importlib.util.module_from_spec(spec);spec.loader.exec_module(planner)
plan=planner.plan(extent_rows,1.03,64,80,current_cell=1254);cell=plan['cell'];offset=np.round(np.array(plan['pivot'])-world_pivot).astype(int)
source_observations={'source':source_path.relative_to(project).as_posix(),'source_sha256':sha(source_path),'native_anchors':{k:v.tolist() for k,v in native.items()},'anchor_basis':'Root manual estimates on saved K02 coordinate-grid diagnostic, with approx +/-15px joint-center uncertainty. These are not automatically detected or anatomical ground truth.','right_hand_evidence':'Astra independently reviewed K02 palm/thumb/web/four-finger relation against A04; higher confidence than K01.','source_units':'Source pixels, normalized once per independent module. No per-frame scale changes.','target_units':'Character/frame pixels at BODY scale; arm bone targets approximate the observed left upper/forearm projected lengths.','fixed_scales':{'UPPER':upper_len/norm(native['E']-native['S']),'FOREARM':fore_len/norm(fore_native),'HAND_GRIP_GUARD':hand_scale,'BLADE':blade_len/norm(blade_native)}}
contract={'id':'R002-FIXED-PARTS-v2','status':'EXPERIMENTAL_NOT_PROMOTED','created_at_utc':datetime.now(timezone.utc).isoformat(),'base_method_version':'0.6','base_method_sha256':sha(project/'METHOD.md'),'variant':'Explicit exception experiment: one-time uniform asset calibration plus plane rotation and translation, not only whole-source translation.','source_observations':source_observations,'canonical_lengths_px':{'upper_arm':upper_len,'forearm':fore_len,'blade':blade_len},'scale_policy':'Fixed per-part calibration shared across all eight frames; positive uniform scales only, no reflection or per-frame deformation.','source_hand_policy':'Reuse exact reviewed hand/grip pixels, do not regenerate fingers for each frame.','depth_order_bottom_to_top':['UPPER','FOREARM','BLADE','HAND_GRIP_GUARD','BODY_WITH_NEAR_EMPTY_LEFT_ARM'],'direction_authority_sha256':sha(project/'direction-layers.json'),'canvas_plan':plan,'world_to_cell_translation':offset.tolist(),'pose_definitions':pose_definitions,'limits':['2D fixed-plane source view; no 3D wrist-roll/foreshortening claim.','Fixed body/left arm; not full-body natural-motion validation.','Source-mask boundaries and joints require visual review before acceptance.','Other seven directions need their own validated sources and layer orders.'],'owner_acceptance':'PENDING'}
contract_path=root/'contracts/fixed-parts-v2.json';put(contract_path,contract)
(assets/'renderer-source.py').write_bytes(Path(__file__).read_bytes())
def transform_part(part,source_anchor,target_anchor,scale,degrees):
    a=scale*rotation(degrees);target=np.array(target_anchor)+offset;translation=target-a@source_anchor;inverse=np.linalg.inv(a);bias=-inverse@translation
    coeffs=(inverse[0,0],inverse[0,1],bias[0],inverse[1,0],inverse[1,1],bias[1])
    rendered=part.transform((cell,cell),Image.Transform.AFFINE,coeffs,resample=Image.Resampling.BICUBIC)
    assert np.linalg.det(a)>0
    return rendered,{'source_to_cell_matrix':[[float(a[0,0]),float(a[0,1]),float(translation[0])],[float(a[1,0]),float(a[1,1]),float(translation[1])]],'uniform_scale':scale,'rotation_deg':degrees,'determinant':float(np.linalg.det(a))}
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',26)
small=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',19)
frames=[];gif=[];contact=Image.new('RGB',(512*4,560*2),'#edf1e9');metrics=[]
for index,(definition,pose) in enumerate(zip(pose_definitions,poses)):
    key,phase,_,_,duration=definition
    right=Image.new('RGBA',(cell,cell),(0,0,0,0));operations=[];hand_render=None
    for name,source_anchor,target_anchor,scale,degrees in pose['transforms']:
        rendered,matrix=transform_part(parts[name]['image'],source_anchor,target_anchor,scale,degrees);right.alpha_composite(rendered)
        if name=='HAND_GRIP_GUARD':hand_render=rendered
        operations.append({'source_id':name,'source_path':parts[name]['path'].relative_to(root).as_posix(),'source_sha256':parts[name]['sha256'],'source_mask_path':parts[name]['mask_path'].relative_to(root).as_posix(),'source_mask_sha256':parts[name]['mask_sha256'],**matrix})
    body_layer=Image.new('RGBA',(cell,cell),(0,0,0,0));body_layer.alpha_composite(body,tuple(offset))
    final=right.copy();final.alpha_composite(body_layer)
    final_path=out/f'NW-{key}.png';final.save(final_path)
    complete_path=preview/f'NW-{key}-complete-source.png';right.save(complete_path)
    ghost=body_layer.copy();ghost.putalpha(ghost.getchannel('A').point(lambda x:round(x*.22)));diagnostic=ghost.copy();diagnostic.alpha_composite(right)
    diagnostic_path=preview/f'NW-{key}-unoccluded.png';diagnostic.save(diagnostic_path)
    measured=Image.new('RGBA',(cell,cell),'#f0f3ed');measured.alpha_composite(diagnostic);draw=ImageDraw.Draw(measured)
    points={name:tuple((pose[name]+offset).tolist()) for name in ['S','E','W','B','TIP']}
    draw.line([points['S'],points['E'],points['W']],fill='#cd4a42',width=4);draw.line([points['B'],points['TIP']],fill='#2686ab',width=3)
    for name,point in points.items():x,y=point;draw.ellipse((x-6,y-6,x+6,y+6),fill='#cd4a42');draw.text((x+12,y+5),name,font=small,fill='#7b302a')
    left=np.array([[403,393],[346,570],[300,705]])+offset;draw.line([tuple(p) for p in left],fill='#3274ad',width=3)
    draw.text((30,30),f'{key} 右上臂 186 / 前臂 143 / 完整劍刃 430 px',font=font,fill='#21433b')
    draw.text((30,70),'紅線為宣告的部件骨架；藍色左臂為原圖人工參考，非自動偵測。',font=font,fill='#526b62')
    measurement_path=preview/f'NW-{key}-lengths.png';measured.convert('RGB').save(measurement_path)
    hand_box=hand_render.getchannel('A').point(lambda x:255 if x>=128 else 0).getbbox();assert hand_box
    expanded=(max(0,hand_box[0]-16),max(0,hand_box[1]-16),min(cell,hand_box[2]+16),min(cell,hand_box[3]+16))
    close=hand_render.crop(expanded);factor=min(4,800/max(close.size));close=close.resize((round(close.width*factor),round(close.height*factor)),Image.Resampling.NEAREST)
    grip_path=preview/f'NW-{key}-grip.png';close.save(grip_path)
    recipe={'version':variant,'frame':key,'contract_path':'contracts/fixed-parts-v2.json','contract_sha256':sha(contract_path),'source_hand_pixels_preserved':True,'canvas':[cell,cell],'pivot':(world_pivot+offset).tolist(),'operations':operations+[{'source_id':'BODY_WITH_NEAR_EMPTY_LEFT_ARM','source_path':body_path.relative_to(project).as_posix(),'path_base':'project_root','source_sha256':sha(body_path),'translation':offset.tolist(),'scale':1.0}],'output_sha256':sha(final_path),'complete_source_sha256':sha(complete_path),'diagnostics':{'unoccluded':diagnostic_path.relative_to(root).as_posix(),'lengths':measurement_path.relative_to(root).as_posix(),'grip':grip_path.relative_to(root).as_posix(),'grip_crop_xyxy':list(expanded),'grip_preview_scale':factor},'acceptance':'PENDING_VISUAL_REVIEW','origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED'}
    recipe_path=out/f'NW-{key}.json';put(recipe_path,recipe)
    metric={'frame':key,'declared_upper_px':float(np.linalg.norm(pose['E']-pose['S'])),'declared_fore_px':float(np.linalg.norm(pose['W']-pose['E'])),'declared_blade_px':float(np.linalg.norm(pose['TIP']-pose['B'])),'elbow_flex_deg':pose['elbow_flex'],'all_transform_determinants_positive':all(op['determinant']>0 for op in operations),'rig_points_are_not_anatomy_detection':True};metrics.append(metric)
    record={'id':key,'phase':phase,'duration_ms':duration,'image':url(final_path),'composition_record':url(recipe_path),'verdict':'固定部件試驗／待審閱','note':'右手來源固定、長度固定；NW 手劍先、身體後。','diagnostics':[{'id':'unoccluded','label':'完整手劍擺位／身體半透明','image':url(diagnostic_path)},{'id':'lengths','label':'骨架長度與左臂參考','image':url(measurement_path)},{'id':'grip','label':'右手握柄放大','image':url(grip_path)},{'id':'complete','label':'完整手劍來源／無身體','image':url(complete_path)}],'layers':[{'id':name,'label':{'UPPER':'固定上臂','FOREARM':'固定前臂','HAND_GRIP_GUARD':'已核對右手／握柄／護手','BLADE':'固定完整劍刃'}[name],'image':url(parts[name]['path']),'sha256':parts[name]['sha256']} for name in ['UPPER','FOREARM','HAND_GRIP_GUARD','BLADE']]+[{'id':'BODY','label':'身體與空左手','image':url(body_path),'sha256':sha(body_path)}],'sources':[{'label':'固定部件試驗契約','path':url(contract_path)},{'label':'原始 K02 產圖提示詞','path':url(source_path.parent/'prompt.txt')},{'label':'右手校準來源','path':url(root/'attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png')},{'label':'使用者回饋','path':url(root/'feedback.json')},{'label':'方向疊序','path':'../direction-layers.json'}]};frames.append(record)
    for color,label in [('#edf1e9','light'),('#202d35','dark'),('#087ac2','blue')]:bg=Image.new('RGBA',(cell,cell),color);bg.alpha_composite(final);bg.convert('RGB').save(preview/f'NW-{key}-{label}.png')
    thumb=Image.new('RGBA',(cell,cell),'#edf1e9');thumb.alpha_composite(final);thumb=thumb.convert('RGB').resize((512,512),Image.Resampling.LANCZOS);contact.paste(thumb,((index%4)*512,(index//4)*560));ImageDraw.Draw(contact).text(((index%4)*512+16,(index//4)*560+526),key+' / '+variant,fill='#23443a');gif.append(thumb.resize((420,420),Image.Resampling.LANCZOS))
contact.save(preview/'NW-contact.png');gif[0].save(preview/'NW-cycle.gif',save_all=True,append_images=gif[1:],duration=[x[4] for x in pose_definitions],loop=0,disposal=2)
put(root/'checks/fixed-parts-FP02-lengths.json',{'metrics':metrics,'limits':'Lengths are exact declared 2D rig endpoints, not image-detected biological lengths. Source-anchor uncertainty and visual seams remain subject to review.'})
put(out/'index.json',{'version':variant,'frames':frames,'frame_count':8,'owner_acceptance':'PENDING','source_status':'EXPERIMENTAL_FIXED_PARTS','raw_pose_sources_retained_separately':True})
print(json.dumps({'status':'RENDERED_NOT_ACCEPTED','variant':variant,'frames':8,'cell':cell,'sources_reflected':False,'canonical_lengths':[upper_len,fore_len,blade_len],'contact':str(preview/'NW-contact.png')},ensure_ascii=False))
