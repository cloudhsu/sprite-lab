"""Image-agent graphic observations -> retained geometry/conditional estimates.

The raw observations remain immutable. This is NOT an automatic pose detector.
"""
from pathlib import Path
import hashlib, importlib.util, json, math, subprocess, sys
from PIL import Image
root=Path(__file__).resolve().parent; project=root.parents[2]
sys.path.insert(0,str(project/'tools'))
from projection_length import conditional_length, weapon_axis
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tool=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\guide3d\guide3d_pose_compare.py')
guides=json.loads((root/'contracts/guide-map.json').read_text(encoding='utf-8'))
contract=json.loads((root/'contracts/ab-v1.json').read_text(encoding='utf-8'))
camera=json.loads((root.parent/'R004/variants/V05/projection/camera.json').read_text(encoding='utf-8'))
rig={f['frame']:f for f in json.loads((root.parent/'R004/variants/V05/model/rig-v5.json').read_text(encoding='utf-8'))['frames']}
mapping={'head_center':'head','guard_center':'guard','blade_tip':'tip','pommel_center':'pommel'}
for side in ['R','L']:
    mapping.update({side+'shoulder_proxy':side+'shoulder',side+'elbow_proxy':side+'elbow',
                    side+'hand_center':side+'wrist',side+'knee_proxy':side+'knee',side+'sole_proxy':side+'plant'})
scores={'high':.8,'medium_high':.75,'medium':.65,'medium_low':.5,'low':.35}
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

for file in sorted((root/'observations/raw').glob('*.json')):
    data=json.loads(file.read_text(encoding='utf-8'))
    for case in data.get('cases',[data]):
        case_id=case.get('case_id')
        if not case_id or not case.get('points'):continue
        dest=root/'checks/pose'/case_id
        if dest.exists():continue
        source=root/'attempts'/case_id/'raw.png';digest=sha(source)
        assert digest==case['sha256'],case_id
        image=Image.open(source);assert image.size==(1254,1254)
        frame='F03' if '-F03-' in case_id else 'F05'
        points=case['points'];unknown=set(points)-set(mapping)
        if unknown:raise ValueError('Unexpected protocol names '+str(unknown))
        edges=[]
        for side in ['R','L']:
            edges += [[side+'shoulder_proxy',side+'elbow_proxy'],[side+'elbow_proxy',side+'hand_center']]
        edges += [['guard_center','blade_tip']]
        edges=[e for e in edges if all(n in points for n in e)]
        header={'sha256':digest,'width':1254,'height':1254}
        expected={'version':1,'case_id':case_id,'image':header,
                  'joints':{n:{'xy':guides[frame]['points'][mapping[n]],'required':True} for n in points},
                  'edges':edges,'attachments':{},'thresholds':{k:contract['program_thresholds'][k] for k in ['position_px','angle_deg','min_confidence']}}
        derived=[];descriptive=[]
        for n,p in points.items():
            visible=p['status'] in ['visible','visible_proxy','visible_sole_proxy'] and p.get('xy') is not None
            confidence=scores.get(str(p.get('confidence','')).lower().replace('-','_').replace(' ','_'),0)
            derived.append({'name':n,'status':'visible' if visible else ('occluded' if p['status']=='occluded' else 'unknown'),
                            'xy':p.get('xy') if visible else None,'confidence':confidence if visible else 0,
                            'evidence':p.get('evidence','')+' [Explicit graphic-feature protocol; not an anatomical bone observation.]'})
            if visible:descriptive.append({'name':n,'distance_px':math.dist(p['xy'],expected['joints'][n]['xy']),
                                           'observed':p['xy'],'expected':expected['joints'][n]['xy'],
                                           'error_px':p.get('approx_error_px'),'source_status':p['status']})
        by_name={p['name']:p for p in derived}
        observed={'version':1,'case_id':case_id,'image':header,
                  'observer':{'method':'existing_image_agent_graphic_proposal','model':None,'expected_pose_seen':True},
                  'joints':derived,'edges':[{'from':a,'to':b,
                    'status':'visible' if by_name[a]['status']==by_name[b]['status']=='visible' else 'unknown',
                    'confidence':min(by_name[a]['confidence'],by_name[b]['confidence']),
                    'evidence':'Endpoint graphic proxies independently located in actual source image.'} for a,b in edges],
                  'attachments':[]}
        dest.mkdir(parents=True)
        put(dest/'expected.json',expected);put(dest/'observed-derived.json',observed)
        put(dest/'derivation.json',{'source_observation':file.relative_to(root).as_posix(),'source_observation_sha256':sha(file),
             'image_sha256':digest,'raw_image_unmodified':True,'comparison_tool_sha256':sha(tool),
             'protocol_sha256':sha(root/'contracts/LANDMARK_PROTOCOL.md'),'confidence_ordinal_encoding':scores,
             'confidence_not_calibrated_probability':True,'current_expected_numeric_coordinates_given_to_observer':False,
             'expected_pose_concept_seen':True,'anatomical_bone_claim':False})
        args=[sys.executable,str(tool),'--image',str(source),'--expected',str(dest/'expected.json'),
              '--observed',str(dest/'observed-derived.json'),'--report',str(dest/'report.json'),'--overlay',str(dest/'overlay.png')]
        run=subprocess.run(args,capture_output=True)
        (dest/'stdout.txt').write_bytes(run.stdout);(dest/'stderr.txt').write_bytes(run.stderr)
        put(dest/'execution.json',{'args':args,'exit_code':run.returncode})
        if run.returncode:raise RuntimeError(run.stderr.decode('utf-8',errors='replace'))
        pitch=math.radians(camera['pitch_degrees']);yaw=math.radians(camera['views']['NW'])
        normal=[-math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)]
        scale=camera['scale_px_per_unit']*guides[frame]['scale_from512'];lengths=[]
        for a,b in edges:
            if 'blade' in b:continue
            if any(points[n].get('xy') is None for n in [a,b]):continue
            ma,mb=mapping[a],mapping[b]
            estimate=conditional_length(rig[frame]['joints'][ma],rig[frame]['joints'][mb],points[a]['xy'],points[b]['xy'],
                       normal,scale,points[a].get('approx_error_px') or 0,points[b].get('approx_error_px') or 0)
            estimate.update({'from':a,'to':b});lengths.append(estimate)
        axis={'status':'UNKNOWN','reason':'One or more actual weapon points not visible.'}
        names=['pommel_center','guard_center','blade_tip']
        if all(n in points and points[n].get('xy') is not None for n in names):
            axis=weapon_axis(*(points[n]['xy'] for n in names),errors=tuple(points[n].get('approx_error_px') or 0 for n in names),
                             tolerance=contract['program_thresholds']['weapon_axis_tolerance_deg'])
        put(dest/'conditional-lengths.json',{'scale':scale,'normal':normal,'links':lengths,'method_sha256':sha(project/'tools/projection_length.py')})
        put(dest/'weapon-axis.json',axis);put(dest/'graphic-distances.json',descriptive)
        report=json.loads((dest/'report.json').read_text(encoding='utf-8'))
        md=[f'# {case_id} 原圖圖像特徵比較','',f'圖片SHA256：{digest}',
            '',f'標點推導的幾何比較：**{report["status"]}**；武器同軸：**{axis["status"]}**。這不是自動骨架偵測。',
            '', '| 圖像特徵 | 觀測xy | 預期xy | 差px |','| --- | --- | --- | --- |']
        for p in descriptive:md.append(f'| {p["name"]} | {p["observed"]} | {[round(x,1) for x in p["expected"]]} | {p["distance_px"]:.1f} |')
        md+=['','## 透視縮短條件估計','',
             '假設生成圖保留原3D骨段方向。單張2D無法唯一恢復3D；衣甲與手塊是控制鏈代理，不是生物學骨長。區間只含標點誤差。',
             '', '| 鏈 | q | 3D基準長 | 條件等效長 | 標點誤差區間 |','| --- | --- | --- | --- | --- |']
        for p in lengths:
            val='不可靠' if p['conditional_scene_length'] is None else f'{p["conditional_scene_length"]:.3f}'
            md.append(f'| {p["from"]}→{p["to"]} | {p["q"]:.3f} | {p["expected_scene_length"]:.3f} | {val} | {p["endpoint_only_interval"]} |')
        md+=['','## 武器剛性','',json.dumps(axis,ensure_ascii=False),'',
             '被遮點維持未知；比較器REVIEW可能來自覆蓋不足，不能當作可見缺陷或通過。手別與腕姿另見原始視覺觀測。','']
        (dest/'MEASUREMENT.md').write_text('\n'.join(md),encoding='utf-8')
        print(json.dumps({'case':case_id,'geometry':report['status'],'weapon':axis['status'],'conditional_links':len(lengths)}),flush=True)
