"""Keep raw observer proposals; derive strict tool inputs and descriptive proxies.

This is measurement of actual retained images, not an image landmark detector.
Visible clothing/sole proxies are not silently promoted to anatomical joints.
"""
from pathlib import Path
import json,hashlib,subprocess,sys,math,time
from datetime import datetime,timezone
from PIL import Image
root=Path(__file__).resolve().parent;project=root.parents[2]
tool=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\guide3d\guide3d_pose_compare.py')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
guides=json.loads((root/'contracts/guide-map.json').read_text(encoding='utf-8'))
contract=json.loads((root/'contracts/formal-trial-v1.json').read_text(encoding='utf-8'))
proposals={}
for file in sorted((root/'observations/raw').glob('*.json')):
    raw=json.loads(file.read_text(encoding='utf-8'))
    cases=raw.get('cases',[raw])
    for case in cases:
        if 'case_id' not in case:continue
        key=case['case_id']
        if key in proposals:assert proposals[key][0]['points']==case['points'];continue
        proposals[key]=(case,file,raw.get('observer',case.get('observer',{})))
scores={'high':.8,'medium_high':.75,'medium':.65,'medium_low':.5,'low':.35}
for case_id,(raw,file,observer_meta) in proposals.items():
    dest=root/'checks/pose'/case_id
    if dest.exists():continue
    dest.mkdir(parents=True)
    source=root/'attempts'/case_id/'raw.png';im=Image.open(source);assert im.size==(1254,1254)
    digest=sha(source);assert digest==raw['sha256'];frame='F03' if '-F03-' in case_id else 'F05';arm='-RIGHT-ARM-' in case_id
    names=list(raw['points']);points=guides[frame]['points']
    expected_xy={name:points[{'Lhand':'Lwrist','Rhand':'Rwrist'}.get(name,name)] for name in names}
    edge_names=([['Rshoulder','Relbow'],['Relbow','Rhand'],['Rhand','guard'],['guard','tip']] if arm else [['Lshoulder','Lelbow'],['Lelbow','Lhand'],['Lhip','Lknee'],['Rhip','Rknee'],['Lknee','Lplant'],['Rknee','Rplant']])
    header={'sha256':digest,'width':im.width,'height':im.height}
    expected={'version':1,'case_id':case_id,'image':header,'joints':{name:{'xy':expected_xy[name],'required':name not in ['Lhip','Rhip']} for name in names},'edges':edge_names,'attachments':{'weapon':{'joint':'Rhand','chain':['Rshoulder','Relbow','Rhand']}} if arm else {},'thresholds':{'position_px':contract['position_threshold_px'],'angle_deg':contract['angle_threshold_deg'],'min_confidence':contract['min_confidence']}}
    joints=[];strict={};proxy_metrics=[]
    for name,p in raw['points'].items():
        original=p['status'];status=original if original in ['visible','unknown','occluded'] else 'unknown';xy=p.get('xy') if status=='visible' else None
        confidence=scores.get(p.get('confidence'),0.0) if status=='visible' else 0.0
        evidence=p['evidence']
        if original not in ['visible','unknown','occluded']:evidence+=' [Raw status '+original+' retained as proxy only; not promoted to observed anatomical joint/contact.]'
        row={'name':name,'status':status,'xy':xy,'confidence':confidence,'evidence':evidence};joints.append(row);strict[name]=row
        if p.get('xy') is not None:
            distance=math.dist(p['xy'],expected_xy[name]);proxy_metrics.append({'point':name,'source_status':original,'observed_proposal_xy':p['xy'],'expected_projection_xy':expected_xy[name],'distance_px':distance,'observer_uncertainty_px':p.get('approx_error_px'),'role':'Direct visible estimate' if original=='visible' else 'Descriptive clothing/sole proxy; not anatomical/contact truth'})
    edges=[]
    for edge in raw.get('visible_edges',[]):
        a,b=edge['from'],edge['to'];visible=strict[a]['status']=='visible' and strict[b]['status']=='visible'
        edges.append({'from':a,'to':b,'status':'visible' if visible else 'unknown','confidence':min(strict[a]['confidence'],strict[b]['confidence']) if visible else 0,'evidence':edge['evidence']+('' if visible else ' Endpoint anatomical position is not fully observed.')})
    attachments=[]
    if arm:
        supported=raw.get('hand_anatomy',{}).get('handedness')=='RIGHT_SUPPORTED'
        attachments=[{'name':'weapon','joint':'Rhand' if supported else None,'status':'visible' if supported else 'unknown','confidence':.75 if supported else 0,'evidence':raw.get('hand_anatomy',{}).get('thumb_and_web','Hand side not independently resolved.')}]
    observed={'version':1,'case_id':case_id,'image':header,'observer':{'method':'existing_image_agent_proposal','model':None,'expected_pose_seen':True},'joints':joints,'edges':edges,'attachments':attachments}
    put(dest/'expected.json',expected);put(dest/'observed-derived.json',observed)
    put(dest/'derivation.json',{'raw_path':file.relative_to(root).as_posix(),'raw_sha256':sha(file),'expected_pose_seen':True,'current_case_expected_coordinates_supplied':False,'source_meta':observer_meta,'confidence_encoding':scores,'confidence_note':'Ordinal root encoding of qualitative labels for tool gating,not model-calibrated probability; raw qualitative values retained.','proxy_policy':'visible_proxy/visible_sole_proxy -> unknown/null in strict tool input. Their coordinates remain only in descriptive proxy measurements.','image_unmodified':True,'source_image_sha256':digest,'tool_sha256':sha(tool)})
    lengths=[]
    pairs=edge_names+([['Lplant','Rplant']] if not arm else [])
    for a,b in pairs:
        p=raw['points'][a];q=raw['points'][b]
        if p.get('xy') is None or q.get('xy') is None:continue
        ex=expected_xy[a];ey=expected_xy[b];olen=math.dist(p['xy'],q['xy']);elen=math.dist(ex,ey)
        oa=math.degrees(math.atan2(q['xy'][1]-p['xy'][1],q['xy'][0]-p['xy'][0]));ea=math.degrees(math.atan2(ey[1]-ex[1],ey[0]-ex[0]));angle=abs((oa-ea+180)%360-180)
        lengths.append({'from':a,'to':b,'observed_projected_link_px':olen,'expected_projected_link_px':elen,'length_ratio':olen/elen if elen else None,'direction_difference_deg':angle,'source_statuses':[p['status'],q['status']],'scope':'Projected control-link or stance-baseline comparison,not biological bone length or3D reconstruction; no new pass threshold invented.'})
    put(dest/'descriptive-proxy-metrics.json',{'points':proxy_metrics,'links':lengths})
    command=[sys.executable,str(tool),'--image',str(source),'--expected',str(dest/'expected.json'),'--observed',str(dest/'observed-derived.json'),'--report',str(dest/'report.json'),'--overlay',str(dest/'overlay.png')]
    start=time.monotonic();run=subprocess.run(command,capture_output=True);(dest/'stdout.txt').write_bytes(run.stdout);(dest/'stderr.txt').write_bytes(run.stderr)
    put(dest/'execution.json',{'command':command,'exit_code':run.returncode,'elapsed_seconds':time.monotonic()-start,'scope':'Existing tool execution;exit0 can containFAIL/REVIEW,not acceptance.'})
    if run.returncode:raise SystemExit(run.stderr.decode('utf-8',errors='replace'))
    report=json.loads((dest/'report.json').read_text(encoding='utf-8'))
    md=[f'# {case_id} 圖像觀測比較', '', '資料ID：'+case_id+'｜來源SHA256：'+digest,'',f"既有比較器結果：**{report['status']}**。原圖未對齊／縮放。Astra已見過姿勢概念，expected_pose_seen=true；不能稱盲測。",'', '衣服/鞋底代理點未當成真骨關節或承重接觸點；下表只作描述性差異。','', '| 點 | 原始狀態 | 觀測xy | 3D投影xy | 距離px |','| --- | --- | --- | --- | --- |']
    for p in proxy_metrics:md.append(f"| {p['point']} | {p['source_status']} | {p['observed_proposal_xy']} | {[round(x,1) for x in p['expected_projection_xy']]} | {p['distance_px']:.1f} |")
    md+=['','| 控制鏈 | 觀測投影長px | 預期投影長px | 長度比 | 方向差deg |','| --- | --- | --- | --- | --- |']
    for p in lengths:md.append(f"| {p['from']}→{p['to']} | {p['observed_projected_link_px']:.1f} | {p['expected_projected_link_px']:.1f} | {p['length_ratio']:.2f} | {p['direction_difference_deg']:.1f} |")
    md+=['','原始觀測：[raw]('+str(Path('../../../')/file.relative_to(root)).replace('\\','/')+')；本資料夾保留expected、derived observed、原始工具report與overlay。骨架控制點吻合仍不證明手指/虎口正確。','']
    (dest/'MEASUREMENT.md').write_text('\n'.join(md),encoding='utf-8')
    with (root/'workflow-events.jsonl').open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S05','case':case_id,'status':'COMPARED','tool_verdict':report['status'],'raw_observation':file.relative_to(root).as_posix(),'report':(dest/'report.json').relative_to(root).as_posix()},ensure_ascii=False)+'\n')
    print(json.dumps({'case':case_id,'report_status':report['status'],'checked':report['counts'],'direct_or_proxy_max_distance':max((p['distance_px'] for p in proxy_metrics),default=None)}),flush=True)
