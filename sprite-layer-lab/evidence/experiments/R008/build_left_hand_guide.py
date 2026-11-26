"""One F05 LEFT-arm guide with a defined palm/finger frame and neutral wrist.

This is reference geometry for an image-model trial, never finished artwork or
medical certification. Old Lwrist is retained as hand centre, not relabelled as
a true wrist; the carpal point is explicitly derived 0.035 units proximally.
"""
from pathlib import Path
import hashlib,json,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parent;project=root.parents[2]
sys.path.insert(0,str(root.parent/'R004'))
from pose3d_renderer import render_triangles,camera_project
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def unit(v):
    v=np.asarray(v,dtype=float);n=np.linalg.norm(v)
    if n<1e-10:raise ValueError('degenerate axis')
    return v/n
def left_frame(u,d,rest_axis=(0,-1,0)):
    u=unit(u);d=unit(d);cross=np.cross(u,d)
    if np.linalg.norm(cross)<math.sin(math.radians(2)):
        a=unit(np.asarray(rest_axis)-u*np.dot(rest_axis,u))
    else:a=unit(cross)
    p=-a;t=unit(np.cross(d,p));p=unit(np.cross(t,d))
    return a,p,t
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
faces=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]]
def build(output_root=None,use_forward_pose=False):
    round_root=globals()['root'];root=Path(output_root) if output_root is not None else round_root
    root.joinpath('guides').mkdir(parents=True,exist_ok=True)
    source=round_root.parent/'R004/variants/V05/model/F05-mesh.json'
    original=json.loads(source.read_text(encoding='utf-8'))
    rig=json.loads((round_root.parent/'R004/variants/V05/model/rig-v5.json').read_text(encoding='utf-8'))
    f=next(f for f in rig['frames'] if f['frame']=='F05');j={k:np.asarray(v,dtype=float) for k,v in f['joints'].items()}
    S,E,C=[j[n] for n in ['Lshoulder','Lelbow','Lwrist']]
    if use_forward_pose:
        def rotation(axis,degrees):
            axis=unit(axis);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);angle=math.radians(degrees)
            return np.eye(3)*math.cos(angle)+(1-math.cos(angle))*np.outer(axis,axis)+math.sin(angle)*K
        Rbody=rotation([0,0,1],f['design']['twist'])
        Rshoulder=Rbody@rotation([0,1,0],20)@rotation([1,0,0],-20)
        upper=Rshoulder@np.array([0.,0.,-1.]);hinge=Rshoulder@np.array([0.,-1.,0.])
        distal=rotation(hinge,110)@upper
        E=S+.31*upper;C=E+.27*distal
    u=unit(E-S);d=unit(C-E);a,p,t=left_frame(u,d)
    W=C-.035*d;parts=[m for m in original['parts'] if m['id'] not in [21,22,23]];arm=[];hand=[];joints={}
    def add(id,name,verts,tri,color,handpart=False):
        mesh={'id':id,'name':name,'group':'BODY','vertices':np.asarray(verts).tolist(),'faces':tri,'color':color}
        parts.append(mesh);arm.append(mesh)
        if handpart:hand.append(mesh)
    def box(id,name,center,half,color,basis,handpart=True):
        verts=[np.asarray(center)+np.asarray(basis)@np.array([x*half[0],y*half[1],z*half[2]]) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        add(id,name,verts,faces,color,handpart)
    def cylinder(id,name,A,B,r,color,handpart=False):
        axis=unit(np.asarray(B)-A);v1=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [0,1,0]));v2=np.cross(axis,v1);verts=[];tri=[];n=12
        for centre in [A,B]:
            for k in range(n):verts.append(np.asarray(centre)+r*(math.cos(2*math.pi*k/n)*v1+math.sin(2*math.pi*k/n)*v2))
        verts.extend([A,B])
        for k in range(n):
            q=(k+1)%n;tri.extend([[k,q,k+n],[q,q+n,k+n],[2*n,q,k],[2*n+1,k+n,q+n]])
        add(id,name,verts,tri,color,handpart)
    def sphere(id,name,centre,radii,color,handpart=True):
        verts=[];tri=[];lat=8;lon=12
        for i in range(lat+1):
            theta=math.pi*i/lat
            for k in range(lon):
                phi=2*math.pi*k/lon;local=np.array(radii)*[math.sin(theta)*math.cos(phi),math.cos(theta),math.sin(theta)*math.sin(phi)]
                verts.append(centre+np.column_stack((t,d,p))@local)
        for i in range(lat):
            for k in range(lon):
                m=i*lon+k;n=i*lon+(k+1)%lon;tri.extend([[m,n,m+lon],[n,n+lon,m+lon]])
        add(id,name,verts,tri,color,handpart)
    cylinder(21,'L_UPPER_ARM',S,E,.052,[65,84,111]);cylinder(22,'L_FOREARM_TO_CARPAL',E,W,.038,[147,164,178])
    cylinder(24,'L_WRIST_CUFF',W-.012*d,W+.006*d,.039,[173,184,194])
    basis=np.column_stack((t,d,p));skin=[226,172,132]
    box(23,'L_PALM',W+.035*d,[.032,.035,.0105],skin,basis)
    # Palm/thenar protrusion and dorsal nail plates distinguish surfaces.
    sphere(101,'L_THENAR',W+.027*d+.020*t+.006*p,[.016,.025,.012],[235,182,142])
    for i,(name,x,y,lengths,r,splay) in enumerate([
        ('INDEX',.022,.068,[.030,.022,.016],.0075,4),
        ('MIDDLE',.0075,.073,[.035,.023,.017],.008,0),
        ('RING',-.0085,.070,[.032,.022,.016],.0075,-3),
        ('LITTLE',-.023,.060,[.026,.018,.014],.0065,-6)]):
        point=W+x*t+y*d;joints[name+'_MCP']=point.copy();bend=0
        for k,(length,angle) in enumerate(zip(lengths,[7,12,8])):
            bend+=angle;phi=math.radians(bend);direction=unit(math.cos(phi)*d+math.sin(phi)*p+math.tan(math.radians(splay))*t)
            end=point+length*direction;id=200+i*10+k
            cylinder(id,'L_'+name+'_PHALANX_'+str(k+1),point,end,r,skin,True)
            sphere(id+100,'L_'+name+'_JOINT_'+str(k),point,[r,r,r],skin)
            joints[name+('_PIP' if k==0 else '_DIP' if k==1 else '_TIP')]=end.copy()
            if k==2:
                normal=unit(math.cos(phi)*p-math.sin(phi)*d)
                box(500+i,'L_'+name+'_DORSAL_NAIL',end-.005*direction-r*.94*normal,[r*.60,.005,.001],[246,222,208],np.column_stack((t,direction,normal)))
            point=end
    point=W+.019*d+.025*t+.003*p;joints['THUMB_CMC']=point.copy()
    for k,(length,radial,distal,palmar) in enumerate([(.027,.65,.75,.06),(.024,.48,.88,.10),(.020,.30,.95,.14)]):
        direction=unit(radial*t+distal*d+palmar*p);end=point+length*direction
        cylinder(600+k,'L_THUMB_PHALANX_'+str(k+1),point,end,.009 if k==0 else .008,skin,True)
        sphere(610+k,'L_THUMB_JOINT_'+str(k),point,[.009,.009,.009],skin)
        joints[['THUMB_MCP','THUMB_IP','THUMB_TIP'][k]]=end.copy();point=end
    camera=json.loads((round_root.parent/'R004/variants/V05/projection/camera.json').read_text(encoding='utf-8'))
    scale=camera['scale_px_per_unit']*1254/512;origin=np.array(camera['origin'])*1254/512
    def save_render(meshes,projector,size,scale,origin,path):
        rgba,depth,ids=render_triangles(meshes,projector,size,scale,origin)
        occupied=ids>0;edge=np.zeros(ids.shape,dtype=bool)
        for axis in [0,1]:
            edge|=occupied&(ids!=np.roll(ids,1,axis=axis));edge|=occupied&(ids!=np.roll(ids,-1,axis=axis))
        lines=Image.fromarray((edge*255).astype('uint8'))
        if size>900:lines=lines.filter(ImageFilter.MaxFilter(3))
        im=Image.fromarray(rgba);outline=Image.new('RGBA',im.size,(24,33,43,0));outline.putalpha(lines);im.alpha_composite(outline)
        im.save(path)
        return im,depth,ids
    nw=lambda pts:camera_project(pts,135,30)
    body=[m for m in parts if m['group']=='BODY']
    target,dep,ids=save_render(body,nw,1254,scale,origin,root/'guides/F05-BODY-target.png')
    save_render(parts,nw,1254,scale,origin,root/'guides/F05-full-guide.png')
    hand_vertices=np.concatenate([m['vertices'] for m in hand]);proj=nw(hand_vertices);lo=proj[:,:2].min(0);hi=proj[:,:2].max(0);detail_scale=min(600/(hi-lo+0.03))
    detail_origin=np.array([360,360])-(hi+lo)/2*detail_scale
    save_render(hand,nw,720,detail_scale,detail_origin,root/'guides/LEFT-hand-NW-detail.png')
    def view(normal,up):
        normal=unit(normal);up=unit(np.asarray(up)-normal*np.dot(up,normal));right=-unit(np.cross(up,normal))
        return lambda pts:np.column_stack((np.asarray(pts)@right,-np.asarray(pts)@up,np.asarray(pts)@normal))
    font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',21)
    sheet=Image.new('RGBA',(1440,1520),'#eef2ef');allarm=np.concatenate([m['vertices'] for m in arm])
    for i,(name,projector) in enumerate([('NW TARGET / same pose',nw),('PALM / fingers-up',view(p,d)),('DORSUM / fingers-up',view(-p,d)),('RADIAL THUMB SIDE',view(t,d))]):
        points=projector(allarm);lo=points[:,:2].min(0);hi=points[:,:2].max(0);s=min(630/(hi-lo+.02));o=np.array([360,375])-(hi+lo)/2*s
        image,_,_=save_render(arm,projector,720,s,o,root/f'guides/LEFT-arm-view-{i+1}.png')
        sheet.alpha_composite(image,((i%2)*720,(i//2)*760));ImageDraw.Draw(sheet).text(((i%2)*720+20,(i//2)*760+15),name,font=font,fill='#214e45')
        # Additional hand-only views make the thumb root/ordered digits readable.
        hp=projector(hand_vertices);hl=hp[:,:2].min(0);hh=hp[:,:2].max(0);hs=min(580/(hh-hl+.02));ho=np.array([360,360])-(hl+hh)/2*hs
        save_render(hand,projector,720,hs,ho,root/f'guides/LEFT-hand-view-{i+1}.png')
    sheet.convert('RGB').save(root/'guides/LEFT-arm-multiview.png')
    detail_sheet=Image.new('RGBA',(1440,1480),'#eef2ef')
    for i,label in enumerate(['NW TARGET','PALM','DORSUM','RADIAL THUMB SIDE']):
        detail_sheet.alpha_composite(Image.open(root/f'guides/LEFT-hand-view-{i+1}.png'),((i%2)*720,(i//2)*740));ImageDraw.Draw(detail_sheet).text(((i%2)*720+20,(i//2)*740+12),label,font=font,fill='#214e45')
    detail_sheet.convert('RGB').save(root/'guides/LEFT-hand-multiview.png')
    # Shoulder axial rotation relative to the shortest swing from torso-down.
    twist=math.radians(f['design']['twist']);Rbody=np.array([[math.cos(twist),-math.sin(twist),0],[math.sin(twist),math.cos(twist),0],[0,0,1]])
    ul=Rbody.T@u;al=Rbody.T@a;u0=np.array([0.,0.,-1.]);a0=np.array([0.,-1.,0.]);cross=np.cross(u0,ul)
    if np.linalg.norm(cross)<1e-8:aswing=a0
    else:
        ax=unit(cross);angle=math.acos(np.clip(np.dot(u0,ul),-1,1));aswing=a0*math.cos(angle)+np.cross(ax,a0)*math.sin(angle)+ax*np.dot(ax,a0)*(1-math.cos(angle))
    shoulder_twist=math.degrees(math.atan2(np.dot(ul,np.cross(aswing,al)),np.dot(aswing,al)))
    metadata={'frame':'F05','direction':'NW','body_source':str(source),'body_source_sha256':sha(source),
       'coordinate_system':['forward','anatomical_right','up'],'source_old_Lwrist_semantics':'hand-centre proxy C,not carpal',
       'S':S.tolist(),'E':E.tolist(),'C_hand_center':C.tolist(),'W_carpal':W.tolist(),
       'upper_axis':u.tolist(),'forearm_distal_axis':d.tolist(),'elbow_hinge_axis':a.tolist(),
       'palm_normal':p.tolist(),'radial_thumb_axis':t.tolist(),'ulnar_little_axis':(-t).tolist(),
       'forearm_extra_roll_deg':0,'wrist_flex_extension_deg':0,'wrist_radial_ulnar_deviation_deg':0,
       'upper_arm_length':float(np.linalg.norm(E-S)),'anatomical_forearm_length':float(np.linalg.norm(W-E)),
       'control_elbow_to_hand_center_length':float(np.linalg.norm(C-E)),'elbow_flex_deg':math.degrees(math.acos(np.clip(np.dot(u,d),-1,1))),
       'upper_swing_from_torso_down_deg':math.degrees(math.acos(np.clip(np.dot(u0,ul),-1,1))),
       'shoulder_twist_relative_shortest_swing_deg':shoulder_twist,
       'finger_joints':{k:v.tolist() for k,v in joints.items()},'basis_t_d_p_det':float(np.linalg.det(basis)),
       'q_is_not_medical_proof':True,'validation_status':'PENDING_ROOT_AND_ASTRA_MODEL_TRIAL_REVIEW',
       'single_pose_only':True,'not_final_game_art':True,
       'construction': 'FORWARD_FROM_ANATOMICAL_REST' if use_forward_pose else 'INVERSE_OLD_ELBOW_PLANE',
       'FK_controls':{'shoulder_extension_deg':20,'shoulder_abduction_deg':20,'elbow_flex_deg':110,'extra_shoulder_axial_twist_deg':0,'forearm_extra_roll_deg':0,'wrist_flex_or_deviation_deg':0} if use_forward_pose else None,
       'scope_of_pose_change':'Only emptyLEFT arm changed; main slash,right-arm geometry,body and both legs retained.' if use_forward_pose else 'Retained previous left-arm proxy centres.'}
    put(root/'model/F05-left-hand-rig.json',metadata);put(root/'model/F05-mesh.json',{'frame':'F05','parts':parts})
    np.savez_compressed(root/'model/F05-BODY-depth-ids.npz',depth=dep,ids=ids)
    put(root/'checks/guide-build.json',{'target_size':[1254,1254],'same_camera_as_R004_V05':True,'scale':scale,'origin':origin.tolist(),
        'renderer_sha256':sha(round_root.parent/'R004/pose3d_renderer.py'),'new_guide_builder_sha256':sha(Path(__file__)),
        'guide_sha256':{p.name:sha(p) for p in (root/'guides').glob('*.png')}})
    print(json.dumps({k:metadata[k] for k in ['elbow_flex_deg','upper_swing_from_torso_down_deg','shoulder_twist_relative_shortest_swing_deg','upper_arm_length','anatomical_forearm_length','basis_t_d_p_det']}))
if __name__=='__main__':build(root/'guide-variants/V02',True) if '--forward-v2' in sys.argv else build()
