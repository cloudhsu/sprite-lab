"""Retarget retained full meshes into authored world poses, then depth-render.

These are explicit 3D references, never substitute final sprite artwork.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import copy
import hashlib
import importlib.util
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

APP = relocate(Path(__file__)).resolve().parents[1]
ROOT = APP.parent
BASE = relocate(APP / 'evidence/production/MOTION-002-20261203')
VIEWS = {'N':90, 'NE':45, 'E':0, 'SE':-45, 'S':-90, 'SW':-135, 'W':180, 'NW':135}
TIMES = {'atk02':[95,95,120,65,100,130], 'atk03':[90,130,130,65,90,110,140],
         'idle':[700,400,500,400], 'move':[85]*8, 'dash':[100,65,80,95,120],
         'cast':[100,130,180,90,120,140], 'hurt':[55,95,110,140]}
THEMES = {
 'atk02':['承接第一段低位隨揮','轉腰反向提劍','橫向蓄勢','反向橫掃主動作','沿橫掃隨揮','保持前踏的收勢／接第三段'],
 'atk03':['承接第二段收勢','轉腰蓄力','舉劍過頭','踏穩啟斬','收尾下劈','低位隨揮','回共同待機'],
 'idle':['吐氣末，胸廓回落','吸吐過渡','吸氣峰，胸廓肩背衣服起伏'],
 'move':['左落腳右提膝','左承接右回收','左經過右前擺','右前伸左蹬離','右落腳左提膝','右承接左回收','右經過左前擺','左前伸右蹬離'],
 'dash':['壓低準備','蹬出前傾','短衝伸展','前腳煞停','恢復站姿'],
 'cast':['持劍準備','抬空左手','左掌聚勢','空左掌向前施放','收回左手','回持劍待機'],
 'hurt':['受擊開始後仰','最大回縮屈膝','回彈恢復','回持劍待機']}


def sha(path): return hashlib.sha256(relocate(Path(path)).read_bytes()).hexdigest()
def read(path): return json.loads(relocate(Path(path)).read_text(encoding='utf-8'))
def put(path, value):
    path = relocate(Path(path)); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write('\n')


def unit(v):
    v = np.asarray(v, float); length = np.linalg.norm(v)
    if length < 1e-9: raise ValueError('Zero geometric axis')
    return v / length


def rz(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])


def between(a, b):
    a, b = unit(a), unit(b); cross = np.cross(a, b); dot = float(np.clip(a @ b, -1, 1))
    if np.linalg.norm(cross) < 1e-9:
        if dot > 0: return np.eye(3)
        axis = unit(np.cross(a, [1,0,0] if abs(a[0]) < .8 else [0,1,0]))
        return 2*np.outer(axis, axis)-np.eye(3)
    axis = unit(cross); x,y,z = axis; k = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+k*math.sqrt(1-dot*dot)+(k@k)*(1-dot)


def ik(a, b, length1, length2, pole):
    delta = b-a; distance = float(np.linalg.norm(delta))
    if not abs(length1-length2)+1e-6 < distance < length1+length2-1e-6:
        raise ValueError(f'Unreachable limb: {distance:.4f}, {a.tolist()} -> {b.tolist()}')
    axis = delta/distance; reach = (length1**2-length2**2+distance**2)/(2*distance)
    perpendicular = unit(np.asarray(pole)-axis*np.dot(pole,axis))
    return a+axis*reach+perpendicular*math.sqrt(max(0,length1**2-reach**2))


def designs(rig, original, follow_original):
    rest = rig['frames'][0]['design']; follow = rig['frames'][5]['design']
    def pose(**kw):
        result = copy.deepcopy(rest); result.update(breath=0, rf=-.18, rh=.11, footL=0, footR=0)
        result['lw']=original['Lwrist'].tolist();result.update(kw); return result
    a2 = [pose(**{**follow}),
          pose(hipf=.22, hiph=.80, lean=.14, twist=-10, lf=.66, rw=[.45,.12,1.12], blade=[.55,.5,-.67]),
          pose(hipf=.20, hiph=.81, lean=.12, twist=15, lf=.64, rw=[.32,-.08,1.38], blade=[.15,-.94,.30]),
          pose(hipf=.22, hiph=.79, lean=.15, twist=30, lf=.66, rw=[.78,.12,1.35], blade=[.9,.4,.12]),
          pose(hipf=.21, hiph=.80, lean=.13, twist=38, lf=.64, rw=[.42,.44,1.18], blade=[.15,.95,-.27]),
          pose(hipf=.18, hiph=.82, lean=.10, twist=25, lf=.59, rw=[.30,.36,1.22], blade=[-.25,.9,.36])]
    a2[1]['lw']=((original['Lwrist']+follow_original['Lwrist'])/2).tolist()
    a2[1]['left_transition']=.5
    a3 = [copy.deepcopy(a2[-1]),
          pose(hipf=.14, hiph=.84, lean=.04, twist=20, lf=.56, rw=[.12,.34,1.60], blade=[-.3,.15,.94]),
          pose(hipf=.11, hiph=.85, lean=.035, twist=15, lf=.53, raiseR=.07, rw=[.10,.15,1.93], blade=[-.35,0,.94]),
          pose(hipf=.23, hiph=.77, lean=.16, lf=.68, rw=[.57,.12,1.62], blade=[.6,0,.8]),
          pose(hipf=.27, hiph=.74, lean=.20, twist=-20, lf=.70, rw=[.89,.10,1.24], blade=[.95,0,-.31]),
          pose(hipf=.23, hiph=.77, lean=.16, twist=-25, lf=.66, rw=[.64,.15,.95], blade=[.5,0,-.866]), pose()]
    idle = [pose(breath=b) for b in [0,.5,1]]
    move = []
    for i in range(8):
        t=2*math.pi*i/8; left=.38*math.cos(t); right=-left
        move.append(pose(hiph=.79+.025*math.cos(2*t),lean=.12,twist=8*math.sin(t),lf=left,rf=right,
                         lh=.11+.24*max(0,-math.sin(t)),rh=.11+.24*max(0,math.sin(t)),
                         rw=[.12-.08*math.cos(t),.28,1.02],lw=[.18+.12*math.cos(t),-.31,1.17],
                         blade=[-.15,0,-.989],footL=12*max(0,-math.sin(t)),footR=12*max(0,math.sin(t))))
    dash = [pose(hiph=.73,lean=.13,rw=[.20,.28,1.02]),
            pose(hipf=.10,hiph=.70,lean=.25,lf=.56,rf=-.42,rw=[.20,.30,1.0],lw=[.40,-.3,1.18],blade=[-.5,0,-.866]),
            pose(hipf=.15,hiph=.88,lean=.24,lf=.54,rf=-.35,lh=.27,rh=.34,rw=[.25,.3,1.16],lw=[.48,-.3,1.34],blade=[-.6,0,-.8]),
            pose(hipf=.16,hiph=.74,lean=.07,lf=.64,rf=-.25,rw=[.24,.28,1.04],blade=[.1,0,-.995]),pose()]
    cast = [pose(),pose(lw=[.16,-.35,1.30]),pose(lw=[.36,-.32,1.57],twist=-5),
            pose(lw=[.48,-.29,1.48],lean=.025),pose(lw=[.20,-.35,1.23]),pose()]
    hurt = [pose(hipf=-.06,hiph=.85,lean=-.08,rw=[.02,.28,.96]),
            pose(hipf=-.10,hiph=.77,lean=-.13,rw=[-.02,.29,.94],lw=[-.12,-.34,1.1]),
            pose(hipf=-.04,hiph=.86,lean=-.025,rw=[.03,.28,.95]),pose()]
    return dict(atk02=a2,atk03=a3,idle=idle,move=move,dash=dash,cast=cast,hurt=hurt)


def joints(d, original, follow_original):
    breath=d.get('breath',0)
    j={'hip':np.array([d['hipf'],0,d['hiph']]),'chest':np.array([d['hipf']+d['lean'],0,d['hiph']+.49+.022*breath])}
    j['neck']=j['chest']+[.015,0,.10];j['head']=j['neck']+[.025,0,.19-.012*breath]
    for side,sign in [('R',1),('L',-1)]:
        j[side+'hip']=j['hip']+rz(d['hyaw'])@np.array([0,sign*.14,0])
        j[side+'shoulder']=j['chest']+rz(d['twist'])@np.array([0,sign*.23,d['raiseR'] if side=='R' else -.015])
        j[side+'ankle']=np.array([d['lf'],sign*.18,d['lh']]) if side=='L' else np.array([d.get('rf',-.18),sign*.18,d.get('rh',.11)])
        j[side+'knee']=ik(j[side+'hip'],j[side+'ankle'],.445,.44,[1,0,0])
        j[side+'wrist']=np.asarray(d['rw'] if side=='R' else d['lw'],float)+[0,0,.008*breath]
        if side=='L':
            transition=d.get('left_transition',1)
            pole=transition*(original['Lelbow']-original['Lshoulder'])+(1-transition)*(follow_original['Lelbow']-follow_original['Lshoulder'])
        else: pole=[-1,.35,.02] if d['rw'][2]<1.1 else [.1,1,.05]
        j[side+'elbow']=ik(j[side+'shoulder'],j[side+'wrist'],.31,.27,pole)
    axis=unit(d['blade']);j['guard']=j['Rwrist']+axis*.075;j['tip']=j['guard']+axis*.77;j['pommel']=j['Rwrist']-axis*.09
    j['Lcarpal']=j['Lwrist']-.035*unit(j['Lwrist']-j['Lelbow'])
    return j


def retarget(parts, original, j, d):
    result=[]
    for item in parts:
        m=copy.deepcopy(item);v=np.asarray(item['vertices']);identity=item['id'];q=np.eye(3)
        if identity in [14,15,16]:
            q=between(original['tip']-original['guard'],j['tip']-j['guard']);a=original['Rwrist'];b=j['Rwrist']
        elif identity in [1,2,3,4,5,6,7]:
            if identity==1:
                height=np.clip((v[:,2]-original['hip'][2])/.49,0,1)
                local=v-original['hip'];local[:,:2]*=[1+.10*d.get('breath',0),1+.06*d.get('breath',0)]
                v=local@rz(d['twist']).T+j['hip']
                v[:,0]+=height*d['lean'];v[:,2]+=height*.022*d.get('breath',0)
                m['vertices']=v.tolist();result.append(m);continue
            name={2:'hip',3:'head',4:'head',5:'Rshoulder',6:'Lshoulder',7:'neck'}[identity]
            a=original[name];b=j[name];q=rz(d['hyaw'] if identity==2 else d['twist']*.35)
        else:
            if identity in [11,21]: side='R' if identity==11 else 'L';start,end=side+'shoulder',side+'elbow'
            elif identity in [12,13]: start,end='Relbow','Rwrist'
            elif identity in [22,23,24,101] or identity>=200: start,end='Lelbow','Lcarpal'
            elif identity in [31,41]: side='R' if identity==31 else 'L';start,end=side+'hip',side+'knee'
            elif identity in [32,42]: side='R' if identity==32 else 'L';start,end=side+'knee',side+'ankle'
            elif identity in [33,43,133,143]:
                side='R' if identity in [33,133] else 'L';a=original[side+'ankle'];b=j[side+'ankle']
                if identity>=100:q=between(original[side+'knee']-a,j[side+'knee']-b)
                else:
                    angle=math.radians(d.get('foot'+side,0));q=np.array([[math.cos(angle),0,-math.sin(angle)],[0,1,0],[math.sin(angle),0,math.cos(angle)]])
                m['vertices']=((v-a)@q.T+b).tolist();result.append(m);continue
            else: raise ValueError('Unmapped mesh '+str(identity))
            a=original[start];b=j[start];q=between(original[end]-a,j[end]-b)
        m['vertices']=((v-a)@q.T+b).tolist();result.append(m)
    return result


def build():
    if BASE.exists(): raise ValueError('Retain previous guide build')
    BASE.mkdir(parents=True)
    layer=relocate(ROOT/'sprite-layer-lab/evidence/experiments')
    sources={'rig.json':layer/'R004/variants/V05/model/rig-v5.json','rest-mesh.json':layer/'R014/model/F01-mesh.json',
             'rest-joints.json':layer/'R014/model/F01-landmarks.json','camera.json':layer/'R004/variants/V05/projection/camera.json',
             'renderer.py':layer/'R004/pose3d_renderer.py','follow-mesh.json':layer/'R014/model/F06-mesh.json','follow-joints.json':layer/'R014/model/F06-landmarks.json'}
    source_index=[]
    for name,path in sources.items():
        dst=BASE/'inputs'/name;dst.parent.mkdir(exist_ok=True);dst.write_bytes(path.read_bytes())
        source_index.append({'source':str(path),'copy':str(lab_relative(dst, BASE)),'sha256':sha(path)})
    put(BASE/'inputs/source-index.json',source_index)
    spec=importlib.util.spec_from_file_location('retained_depth_renderer',BASE/'inputs/renderer.py');renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
    rig=read(sources['rig.json']);parts=read(sources['rest-mesh.json'])['parts'];original={k:np.array(v) for k,v in read(sources['rest-joints.json'])['joints'].items()}
    camera=read(sources['camera.json']);scale=camera['scale_px_per_unit']*418/512;origin=np.array(camera['origin'])*418/512
    follow_original={k:np.array(v)for k,v in read(sources['follow-joints.json'])['joints'].items()}
    authored=designs(rig,original,follow_original);meshes={};bounds=[]
    for action,frames in authored.items():
        for i,d in enumerate(frames):
            j=joints(d,original,follow_original);mesh=retarget(parts,original,j,d)
            if action=='atk02'and i==0:
                j=copy.deepcopy(follow_original);mesh=copy.deepcopy(read(sources['follow-mesh.json'])['parts'])
            if (action=='idle'and i==0)or(action in ['atk03','dash','cast','hurt']and i==len(frames)-1)or(action=='cast'and i==0):
                j=copy.deepcopy(original);mesh=copy.deepcopy(parts)
            meshes[action,i]=mesh
            put(BASE/f'world/{action}/F{i+1:02}.json',{'phase':THEMES[action][i],'design':d,'joints':{k:v.tolist()for k,v in j.items()},'parts':mesh,'scope':'Complete kinematic 3D reference, not observed anatomy or final game art'})
            vertices=np.concatenate([m['vertices']for m in mesh])
            for direction,yaw in VIEWS.items():
                projected=renderer.camera_project(vertices,yaw,30);xy=projected[:,:2]*scale+origin
                lo=xy.min(axis=0);hi=xy.max(axis=0)
                bounds.append({'action':action,'frame':i+1,'direction':direction,'lo':lo.tolist(),'hi':hi.tolist()})
                if np.any(lo<10)or np.any(hi>408):raise ValueError(f'Envelope outside common fixed canvas: {bounds[-1]}')
    put(BASE/'envelope.json',{'all_frames_all_eight_views':bounds,'cell':[418,418],'scale':scale,'origin':origin.tolist(),'per_frame_registration':[],'source_camera':'Retained V05; unchanged common world scale/pivot'})
    for action,frames in authored.items():
        for direction,yaw in VIEWS.items():
            atlas=Image.new('RGBA',(1254,1254));line_atlas=Image.new('RGBA',(1254,1254))
            for i,d in enumerate(frames):
                mesh=meshes[action,i];rgba,z,ids=renderer.render_triangles(mesh,lambda v:renderer.camera_project(v,yaw,30),418,scale,origin)
                edge=np.zeros(ids.shape,bool)
                for ax in [0,1]:edge|=(ids>0)&((ids!=np.roll(ids,1,ax))|(ids!=np.roll(ids,-1,ax)))
                rgba[edge]=[30,39,48,255];image=Image.fromarray(rgba)
                folder=BASE/f'guides/{action}/{direction}/F{i+1:02}';folder.mkdir(parents=True)
                image.save(folder/'volume.png')
                line=np.zeros_like(rgba);line[ids>0]=[255,255,255,255];line[edge]=[30,39,48,255]
                Image.fromarray(line).save(folder/'lineart.png')
                np.savez_compressed(folder/'depth-ids.npz',depth=z.astype('float32'),ids=ids)
                j={k:np.array(v)for k,v in read(BASE/f'world/{action}/F{i+1:02}.json')['joints'].items()};names=list(j)
                p=renderer.camera_project([j[n]for n in names],yaw,30);p[:,:2]=p[:,:2]*scale+origin
                put(folder/'projection.json',{'direction':direction,'yaw':yaw,'pitch':30,'points':{n:p[k].tolist()for k,n in enumerate(names)},'grip_proxy_not_wrist':['Rwrist','Lwrist'],'hidden_anatomy':'UNKNOWN_IN_FINAL_ART'})
                atlas.alpha_composite(image,((i%3)*418,(i//3)*418));line_atlas.alpha_composite(Image.fromarray(line),((i%3)*418,(i//3)*418))
            atlas.save(BASE/f'guides/{action}/{direction}/volume-atlas.png');line_atlas.save(BASE/f'guides/{action}/{direction}/line-atlas.png')
    put(BASE/'motion-catalog.json',{'actions':{a:{'phases':THEMES[a],'source_cells':len(v),'times':TIMES[a],'selected_sources':[0,1,2,1]if a=='idle'else list(range(len(v))),'loop':a in ['idle','move']}for a,v in authored.items()},'directions':VIEWS,'new_image_calls':0,'builder_sha256':sha(__file__)})
    print(json.dumps({'world_poses':sum(map(len,authored.values())),'directional_guide_atlases':56,'envelope_pass':True,'new_image_calls':0}))


if __name__=='__main__': build()
