"""One 3D action, eight true orthographic cameras, actual surface-depth guides.

Procedural geometry is a visible pose guide, never a replacement for AI artwork.
Complete parts, source meshes, pixel depths and integer semantic IDs are retained.
"""
from pathlib import Path
import json,math,hashlib,copy,importlib.util,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pose3d_renderer import render_triangles,camera_project
round_root=Path(__file__).resolve().parent;project=round_root.parents[2];root=round_root/'variants/V05';root.mkdir(parents=True,exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def url(p):return '../'+p.relative_to(project).as_posix()
def unit(v):v=np.asarray(v,dtype=float);return v/np.linalg.norm(v)
def rz(v,deg):
    a=np.radians(deg);x,y,z=v;return np.array([x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a),z])
def ik(a,b,l1,l2,pole):
    a=np.asarray(a);b=np.asarray(b);delta=b-a;d=float(np.linalg.norm(delta))
    if not abs(l1-l2)+1e-6<d<l1+l2-1e-6:raise ValueError(f'IK unreachable: {d} for {l1}+{l2}, {a} -> {b}')
    axis=delta/d;x=(l1*l1-l2*l2+d*d)/(2*d);p=np.asarray(pole)-axis*np.dot(pole,axis);p=unit(p)
    return a+axis*x+p*math.sqrt(max(0,l1*l1-x*x))
timeline=json.loads((project/'action-timeline.json').read_text(encoding='utf-8'));assert len(timeline['frames'])==8
designs=[
dict(hipf=0,hiph=.92,lean=0,twist=0,hyaw=0,raiseR=0,lf=.12,lh=.11,rw=[.08,.28,.90],lw=[.04,-.33,1.00],blade=[0,0,-1]),
dict(hipf=-.035,hiph=.92,lean=-.025,twist=15,hyaw=5,raiseR=.04,lf=.12,lh=.11,rw=[.02,.36,1.65],lw=[-.09,-.37,1.18],blade=[.10,0,.995]),
dict(hipf=-.04,hiph=.94,lean=-.01,twist=20,hyaw=5,raiseR=.07,lf=.12,lh=.11,rw=[-.02,.16,2.02],lw=[-.09,-.36,1.23],blade=[-.35,0,.94]),
dict(hipf=.10,hiph=.86,lean=.11,twist=0,hyaw=0,raiseR=.03,lf=.43,lh=.17,rw=[.32,.15,1.85],lw=[-.05,-.40,1.18],blade=[.35,0,.94]),
dict(hipf=.26,hiph=.78,lean=.18,twist=-25,hyaw=-10,raiseR=0,lf=.70,lh=.11,rw=[1.02,.04,1.37],lw=[-.08,-.40,1.11],blade=[.95,0,.31]),
dict(hipf=.26,hiph=.78,lean=.20,twist=-28,hyaw=-10,raiseR=0,lf=.70,lh=.11,rw=[.73,.10,.96],lw=[-.08,-.40,1.10],blade=[.60,0,-.80]),
dict(hipf=.10,hiph=.88,lean=.055,twist=-10,hyaw=-3,raiseR=0,lf=.31,lh=.13,rw=[.15,.28,1.02],lw=[0,-.34,1.02],blade=[0,0,-1])]
designs.append(copy.deepcopy(designs[0]))
rig=[];bone_lengths={'upper_arm':.31,'forearm':.27,'thigh':.445,'shin':.44,'blade':.77}
for i,d in enumerate(designs):
    j={'hip':np.array([d['hipf'],0,d['hiph']]),'chest':np.array([d['hipf']+d['lean'],0,d['hiph']+.49])}
    j['neck']=j['chest']+[.015,0,.10];j['head']=j['neck']+[.025,0,.19]
    for side,sign in [('R',1),('L',-1)]:
        j[side+'hip']=j['hip']+rz([0,sign*.14,0],d['hyaw'])
        j[side+'shoulder']=j['chest']+rz([0,sign*.23,(d['raiseR'] if side=='R' else -.015)],d['twist'])
        j[side+'ankle']=np.array([d['lf'],sign*.18,d['lh']]) if side=='L' else np.array([-.18,sign*.18,.11])
        j[side+'knee']=ik(j[side+'hip'],j[side+'ankle'],.445,.44,[1,0,0])
        j[side+'wrist']=np.asarray(d['rw'] if side=='R' else d['lw'])
        j[side+'elbow']=ik(j[side+'shoulder'],j[side+'wrist'],.31,.27,[-1,.35,.02] if side=='R' and i in (0,6,7) else [.1,sign*1.0,.05])
    axis=unit(d['blade']);j['guard']=j['Rwrist']+axis*.075;j['tip']=j['guard']+axis*.77;j['pommel']=j['Rwrist']-axis*.09
    rig.append({'frame':timeline['frames'][i]['id'],'design':d,'joints':{k:v.tolist() for k,v in j.items()},'blade_axis':axis.tolist()})
assert rig[-1]['joints']==rig[0]['joints']
put(root/'model/rig-v5.json',{'coordinate_system':['forward','anatomical_right','up'],'length_unit':'metres-like arbitrary scene units, not measured anatomy','lengths':bone_lengths,'frames':rig,'scope':'Simplified kinematic scaffold; no muscle dynamics, finger anatomy or collision solver.'})
part_info={1:'TORSO',2:'PELVIS',3:'HEAD',4:'FACE_NOSE',5:'R_SHOULDER_ARMOR',6:'L_SHOULDER_ARMOR',7:'NECK',11:'R_UPPER_ARM',12:'R_FOREARM',13:'R_HAND_PROXY',14:'RIGHT_GRIP',15:'BLADE',16:'GUARD',21:'L_UPPER_ARM',22:'L_FOREARM',23:'EMPTY_L_HAND_PROXY',31:'R_THIGH',32:'R_SHIN',33:'R_BOOT',41:'L_THIGH',42:'L_SHIN',43:'L_BOOT'}
put(root/'model/part-ids.json',{str(k):v for k,v in part_info.items()})
all_meshes=[]
for frame in rig:
    meshes=[];j={k:np.asarray(v) for k,v in frame['joints'].items()};d=frame['design']
    def add(id,vertices,faces,color):meshes.append({'id':id,'name':part_info[id],'group':'RIGHT_ARM_SWORD' if id in [11,12,13,14,15,16] else 'BODY','vertices':np.asarray(vertices).tolist(),'faces':np.asarray(faces,dtype=int).tolist(),'color':color})
    def sphere(id,center,radius,color):
        center=np.asarray(center);vertices=[];faces=[];lat=8;lon=12
        for a in range(lat+1):
            t=np.pi*a/lat
            for b in range(lon):
                p=2*np.pi*b/lon;vertices.append(center+np.array(radius)*[np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)])
        for a in range(lat):
            for b in range(lon):
                c=a*lon+b;n=a*lon+(b+1)%lon;faces.extend([[c,n,c+lon],[n,n+lon,c+lon]])
        add(id,vertices,faces,color)
    def cylinder(id,a,b,r,color):
        a=np.asarray(a);b=np.asarray(b);axis=unit(b-a);u=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [0,1,0]));v=np.cross(axis,u);vertices=[];faces=[];n=10
        for p in [a,b]:
            for k in range(n):vertices.append(p+r*(np.cos(2*np.pi*k/n)*u+np.sin(2*np.pi*k/n)*v))
        vertices.extend([a,b])
        for k in range(n):
            q=(k+1)%n;faces.extend([[k,q,k+n],[q,q+n,k+n],[2*n,q,k],[2*n+1,k+n,q+n]])
        add(id,vertices,faces,color)
    cube_faces=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]]
    def box(id,center,half,color,basis=None):
        basis=np.eye(3) if basis is None else np.asarray(basis);verts=[]
        for a,b,c in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:verts.append(np.asarray(center)+basis@np.array([a*half[0],b*half[1],c*half[2]]))
        add(id,verts,cube_faces,color)
    # Tapered torso: separate shoulder and waist planes retain the twist.
    low=j['hip']+[0,0,.08];high=j['chest'];verts=[]
    for center,width,depth,ang in [(low,.16,.105,d['hyaw']),(high,.23,.12,d['twist'])]:
        for f,r in [(-depth,-width),(depth,-width),(depth,width),(-depth,width)]:verts.append(center+rz([f,r,0],ang))
    add(1,verts,cube_faces,[48,61,95]);box(2,j['hip'],[.115,.16,.10],[72,65,84])
    cylinder(7,j['chest']+[0,0,.025],j['head']+[0,0,-.13],.047,[216,177,145])
    sphere(3,j['head'],[.15,.17,.17],[224,225,233]);box(4,j['head']+[.145,0,-.025],[.035,.064,.062],[226,181,144])
    for side,sign in [('R',1),('L',-1)]:
        shoulder=j[side+'shoulder'];elbow=j[side+'elbow'];wrist=j[side+'wrist'];hip=j[side+'hip'];knee=j[side+'knee'];ankle=j[side+'ankle']
        rid=11 if side=='R' else 21
        sphere(5 if side=='R' else 6,shoulder,[.085,.085,.065],[138,148,163])
        cylinder(rid,shoulder,elbow,.055,[63,77,112] if side=='R' else [52,97,135]);sphere(rid,elbow,[.056]*3,[63,77,112] if side=='R' else [52,97,135])
        cylinder(rid+1,elbow,wrist,.045,[155,160,175] if side=='R' else [109,151,172])
        sphere(rid+2,wrist,[.052,.044,.060],[218,150,127] if side=='R' else [218,184,154])
        leg=31 if side=='R' else 41
        cylinder(leg,hip,knee,.072,[63,68,83]);sphere(leg,knee,[.073]*3,[63,68,83]);cylinder(leg+1,knee,ankle,.058,[57,62,76]);box(leg+2,ankle+[.025,0,-.055],[.135,.07,.055],[48,53,66])
    axis=np.asarray(frame['blade_axis']);lateral=unit(np.array([0,1,0])-axis*axis[1]);normal=unit(np.cross(axis,lateral));blade_basis=np.column_stack((axis,lateral,normal))
    cylinder(14,j['pommel'],j['guard'],.022,[62,55,52]);box(16,j['guard'],[.016,.095,.018],[160,166,178],blade_basis)
    # Real blade prism with a pointed end, not an arrow drawn over the body.
    base=j['guard']+axis*.015;near_tip=j['tip']-axis*.075;verts=[]
    for p,w in [(base,.026),(near_tip,.022)]:
        for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:verts.append(p+lateral*(u*w)+normal*(v*.006))
    verts.append(j['tip']);faces=cube_faces[:2]+cube_faces[4:]
    faces=faces+[[4,5,8],[5,6,8],[6,7,8],[7,4,8]]
    add(15,verts,faces,[189,202,215])
    all_meshes.append(meshes)
    put(root/f'model/{frame["frame"]}-mesh.json',{'frame':frame['frame'],'parts':meshes})
    obj=root/f'model/{frame["frame"]}.obj';offset=1
    with obj.open('x',encoding='utf-8',newline='\n') as f:
        for item in meshes:
            f.write('o '+item['name']+'\n')
            for v in item['vertices']:f.write('v '+' '.join(f'{x:.8f}' for x in v)+'\n')
            for face in item['faces']:f.write('f '+' '.join(str(offset+x) for x in face)+'\n')
            offset+=len(item['vertices'])
# Reuse the existing projection tool and preserve its unconverted rounded output.
legacy_path=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\guide3d\guide3d_project.py')
spec=importlib.util.spec_from_file_location('shared_projector',legacy_path);legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
views=[('N',90),('NE',45),('E',0),('SE',-45),('S',-90),('SW',-135),('W',180),('NW',135)]
old_projection=legacy.project_rig({'frames':[{'joints':f['joints']} for f in rig]},views,math.tan(math.radians(30)))
put(root/'projection/legacy-oblique.json',old_projection)
all_projected=[]
for meshes in all_meshes:
    vertices=np.concatenate([np.asarray(m['vertices']) for m in meshes])
    all_projected.extend(camera_project(vertices,yaw) for _,yaw in views)
stack=np.concatenate(all_projected);lo=stack[:,:2].min(axis=0);hi=stack[:,:2].max(axis=0)
size=512;margin=28;scale=min((size-2*margin)/(hi[0]-lo[0]),(size-2*margin)/(hi[1]-lo[1]));origin=np.array([(size-scale*(hi[0]+lo[0]))/2,(size-scale*(hi[1]+lo[1]))/2]);zlo=float(stack[:,2].min());zhi=float(stack[:,2].max())
put(root/'projection/camera.json',{'type':'ORTHOGRAPHIC','pitch_degrees':30,'views':dict(views),'cell':[size,size],'origin':origin.tolist(),'world_origin':'root ground[0,0,0], not per-frame bbox recenter','scale_px_per_unit':scale,'depth_range_all_frames_views':[zlo,zhi],'legacy_tool':{'path':str(legacy_path),'sha256':sha(legacy_path)},'legacy_conversion':'legacy y*cos(pitch); cameraDepth=legacy d*cos(pitch)+world h*sin(pitch); no mean-part-depth occlusion used.'})
metrics=[];catalog_dirs={};corrected={};font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18)
for view,yaw in views:
    frames=[];contact=Image.new('RGB',(size*4,(size+40)*2),'#eef2ef');gif=[];corrected[view]=[]
    for index,(frame,meshes) in enumerate(zip(rig,all_meshes)):
        key=frame['frame'];folder=root/f'renders/{view}/{key}';folder.mkdir(parents=True,exist_ok=False)
        projector=lambda p:camera_project(p,yaw)
        rgb,z,ids=render_triangles(meshes,projector,size,scale,origin)
        body,bz,bids=render_triangles(meshes,projector,size,scale,origin,'BODY');arm,az,aids=render_triangles(meshes,projector,size,scale,origin,'RIGHT_ARM_SWORD')
        arm_present=arm[:,:,3]>0;body_present=body[:,:,3]>0
        front=arm_present&body_present&(az>bz+1e-10);back=arm_present&~front
        far=arm.copy();far[~back]=0;near=arm.copy();near[~front]=0
        # Visible-ID discontinuities form clean line guides, not artist linework.
        edge=np.zeros(ids.shape,dtype=bool)
        edge[:-1]|=ids[:-1]!=ids[1:];edge[1:]|=ids[:-1]!=ids[1:];edge[:,:-1]|=ids[:,:-1]!=ids[:,1:];edge[:,1:]|=ids[:,:-1]!=ids[:,1:];edge&=ids>0
        outline=np.zeros_like(rgb);outline[edge]=[30,39,48,255]
        final=Image.fromarray(rgb,'RGBA');final.alpha_composite(Image.fromarray(outline,'RGBA'))
        rebuild=Image.new('RGBA',(size,size),(0,0,0,0));actual_layers=[]
        for name,array in [('01-RIGHT-BACK',far),('02-BODY',body),('03-RIGHT-FRONT',near),('04-LINES',outline)]:
            if not array[:,:,3].any():continue
            p=folder/(name+'.png');Image.fromarray(array,'RGBA').save(p);mask=folder/(name+'-alpha.png');Image.fromarray(array[:,:,3],'L').save(mask);rebuild.alpha_composite(Image.fromarray(array,'RGBA'))
            actual_layers.append({'id':name,'label':name,'image':url(p),'sha256':sha(p)})
        assert np.array_equal(np.asarray(final),np.asarray(rebuild)),(view,key,'depth split recomposition')
        fp=folder/'color-shading.png';final.save(fp)
        line=np.zeros_like(rgb);line[ids>0]=[255,255,255,255];line[edge]=[30,39,48,255];Image.fromarray(line,'RGBA').save(folder/'lineart.png')
        Image.fromarray(body,'RGBA').save(folder/'complete-body.png');Image.fromarray(arm,'RGBA').save(folder/'complete-right-arm-sword.png')
        ghost=Image.fromarray(body,'RGBA');ghost.putalpha(ghost.getchannel('A').point(lambda x:round(x*.18)));ghost.alpha_composite(Image.fromarray(arm,'RGBA'));ghost.save(folder/'xray-complete.png')
        depth_code=np.zeros(ids.shape,dtype=np.uint16);visible=ids>0;depth_code[visible]=np.clip(1+65534*(z[visible]-zlo)/(zhi-zlo),1,65535).astype(np.uint16);Image.fromarray(depth_code).save(folder/'depth16.png');Image.fromarray(ids).save(folder/'part-id16.png')
        id_preview=np.zeros_like(rgb)
        for pid in part_info:id_preview[ids==pid]=[(pid*83)%192+40,(pid*47)%192+40,(pid*113)%192+40,255]
        Image.fromarray(id_preview,'RGBA').save(folder/'part-id-preview.png')
        np.savez_compressed(folder/'pixel-depth-and-ids.npz',camera_depth=z.astype(np.float32),part_ids=ids,complete_body_depth=bz.astype(np.float32),complete_weapon_arm_depth=az.astype(np.float32))
        joints={name:(camera_project(np.asarray([p]),yaw)[0]).tolist() for name,p in frame['joints'].items()};corrected[view].append({'frame':key,'joints':joints})
        # Assert contraction under a unit orthographic camera, not generated-art anatomy.
        max_ratio=0
        for a,b,length in [('Rshoulder','Relbow',.31),('Relbow','Rwrist',.27),('Lshoulder','Lelbow',.31),('Lelbow','Lwrist',.27),('Rhip','Rknee',.445),('Rknee','Rankle',.44),('Lhip','Lknee',.445),('Lknee','Lankle',.44),('guard','tip',.77)]:
            world_dist=np.linalg.norm(np.asarray(frame['joints'][a])-frame['joints'][b]);assert abs(world_dist-length)<1e-8
            ratio=np.linalg.norm(np.asarray(joints[a])[:2]-np.asarray(joints[b])[:2])/length;assert ratio<=1+1e-9;max_ratio=max(max_ratio,float(ratio))
        edge_touch=bool(visible[0].any() or visible[-1].any() or visible[:,0].any() or visible[:,-1].any());assert not edge_touch
        metric={'view':view,'frame':key,'recomposition_pixels_equal':True,'edge_touch':edge_touch,'max_projected_to_world_length_ratio':max_ratio,'right_arm_pixels_occluded_by_body':int((arm_present&body_present&~front).sum()),'right_arm_pixels_in_front_of_body':int(front.sum()),'3d_points_are_not_image_observations':True};metrics.append(metric)
        recipe={'view':view,'frame':key,'mesh_path':f'model/{key}-mesh.json','mesh_sha256':sha(root/f'model/{key}-mesh.json'),'camera':'projection/camera.json','camera_sha256':sha(root/'projection/camera.json'),'actual_layers':actual_layers,'layer_rule':'Complete3D groups rendered independently; right-arm back/front masks determined per pixel by triangle-interpolated camera Z, not fixed all-direction painter order. Transparent/disjoint arm pixels assigned to back pass. Lines applied last.','anatomical_source_ids':'model/part-ids.json','final_sha256':sha(fp),'metrics':metric,'acceptance':'GEOMETRY_GUIDE_ONLY_NOT_FINAL_ART'}
        put(folder/'composition.json',recipe)
        modes=[('lineart','線稿／幾何邊界','lineart.png'),('xray','半透明身體／完整手劍','xray-complete.png'),('complete','完整右臂與劍／無遮擋','complete-right-arm-sword.png'),('body','完整身體來源','complete-body.png'),('depth','深度圖／近亮遠暗','depth16.png'),('parts','可見部件ID','part-id-preview.png')]
        frames.append({'id':key,'phase':timeline['frames'][index]['phase'],'duration_ms':timeline['frames'][index]['duration_ms'],'image':url(fp),'composition_record':url(folder/'composition.json'),'verdict':'3D動作導引／非完成美術','note':timeline['frames'][index]['focal'],'diagnostics':[{'id':a,'label':b,'image':url(folder/c)} for a,b,c in modes],'layers':actual_layers,'sources':[{'label':'本格3D模型OBJ','path':url(root/f'model/{key}.obj')},{'label':'本格網格與部件身分','path':url(root/f'model/{key}-mesh.json')},{'label':'全部八格3D骨架','path':url(root/'model/rig-v5.json')},{'label':'完整共同動作主題','path':'../action-timeline.json'},{'label':'逐像素深度／部件ID資料','path':url(folder/'pixel-depth-and-ids.npz')},{'label':'整數部件ID原圖','path':url(folder/'part-id16.png')}]})
        preview=Image.new('RGBA',(size,size),'#eef2ef');preview.alpha_composite(final);preview=preview.convert('RGB');contact.paste(preview,((index%4)*size,(index//4)*(size+40)));ImageDraw.Draw(contact).text(((index%4)*size+12,(index//4)*(size+40)+size+10),key+' '+timeline['frames'][index]['phase'],font=font,fill='#21443d');gif.append(preview)
        print(view+' '+key,flush=True)
    assert sha(root/f'renders/{view}/F01/color-shading.png')==sha(root/f'renders/{view}/F08/color-shading.png')
    previews=root/'previews';previews.mkdir(exist_ok=True);contact.save(previews/f'{view}-contact.png');gif[0].save(previews/f'{view}-cycle.gif',save_all=True,append_images=gif[1:],duration=[x['duration_ms'] for x in timeline['frames']],loop=0,disposal=2)
    catalog_dirs[view]={'status':'GEOMETRY_GUIDE','sequence_label':'同一3D動作／8格正交投影導引','note':'色塊、線稿、完整手劍、半透明身體、深度及部件ID皆可切換。右手橘紅、空左臂藍色僅為辨識導引；手指尚無解剖模型。','frames':frames,'preview_gif':url(previews/f'{view}-cycle.gif'),'contact_sheet':url(previews/f'{view}-contact.png')}
put(root/'projection/true-orthographic.json',{'pitch':30,'views':corrected,'coordinates':'x,y,cameraZ in scene units, before shared pixel scale/origin'})
put(root/'checks/geometry-validation.json',{'status':'PASS_GEOMETRY_CHECKS','scope':'Simplified3D geometry/projection/depth only; not AI art or human-motion acceptance.','frames':8,'views':8,'images':64,'constant3d_bone_lengths':True,'F03_elbow_above_shoulder':rig[2]['joints']['Relbow'][2]>rig[2]['joints']['Rshoulder'][2],'F03_grip_above_head':rig[2]['joints']['Rwrist'][2]>rig[2]['joints']['head'][2]+.17,'F05_F06_left_foot_same':rig[4]['joints']['Lankle']==rig[5]['joints']['Lankle'],'F08_F01_same_3d_pose':rig[-1]['joints']==rig[0]['joints'],'all_view_loop_images_identical':True,'metrics':metrics})
put(root/'catalog-entry.json',{'id':'R004-G3D-V05','label':'R004-G3D-V05 · 同一3D動作／八方向線稿與色塊','artifact_kind':'GEOMETRY_GUIDE','method_version':'0.9','status':'GEOMETRY_GUIDE','record':url(root/'00_README.md'),'note':'共同3D人體代理與劍的八格動作，僅改相機方位；是產圖底稿而非最終白髮劍士美術。','models':{'orchestrator':'本機3D幾何導引','tool':'既有guide3d投影＋三角形Z-buffer','image_model':None,'note':'本版本無AI產圖呼叫；各模型／原始產圖另見R003與R002。'},'directions':catalog_dirs,'owner_acceptance':'PENDING'})
print(json.dumps({'status':'RENDERED_GEOMETRY_ONLY','views':8,'frames':8,'guide_sets':64,'scale':scale,'origin':origin.tolist()}))
