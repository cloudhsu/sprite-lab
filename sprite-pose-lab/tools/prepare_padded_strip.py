"""R031+ trial: preserve rendered scale context in a declared 3:1 column sheet."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import json
import shutil
import importlib.util
import sys
import numpy as np
from PIL import Image
import motion_production as p

WIDTH,HEIGHT,CELL,TOP=3344,1115,418,348
VIEWS={'N':'strict BACK view, no front face; anatomical RIGHT is screen-right',
 'NE':'back three-quarter facing screen-right, near RIGHT weapon arm, far LEFT empty arm',
 'E':'SIDE profile facing screen-right, near RIGHT weapon arm, far LEFT empty arm',
 'SE':'front three-quarter facing screen-right, near RIGHT weapon arm, far LEFT empty arm',
 'S':'FRONT view; anatomical RIGHT sword appears screen-left, LEFT empty screen-right',
 'SW':'front three-quarter facing screen-left; near LEFT arm empty, far RIGHT holds sword',
 'W':'SIDE profile facing screen-left; near LEFT sleeve connects EMPTY hand; far RIGHT grip can be hidden',
 'NW':'back three-quarter facing screen-left; near LEFT empty arm, far RIGHT sword may be hidden'}
IDENTITY='Same silver-white short layered hair, navy fitted SHORT coat with pale-gray edging, silver-gray shoulder plates/bracers, brown belt, dark trousers and rounded leather boots. Straight silver blade and simple gray guard. Clean dark outlines, full flat color, two-step cel shading. No gold buttons, red blade,3D blocks or effects.'

def prepare_atk01_n(round_id,directions):
    """Scoped N repair; old producer has no atk01 authoring branch."""
    if directions!=['N']:raise ValueError('Legacy surface repair is N-only')
    base=relocate(p.APP/'evidence/experiments'/round_id)
    if base.exists():raise ValueError('Retain existing round')
    base.mkdir(parents=True);inp=base/'inputs';inp.mkdir()
    for name,source in [('identity.png',relocate(p.APP/'evidence/experiments/R011/inputs/identity.png')),('producer.py',relocate(Path(p.__file__))),('exporter.py',p.APP/'tools/export_action_atlas.py'),('renderer.py',p.PRODUCTION/'inputs/renderer.py')]:shutil.copyfile(source,inp/name)
    catalog=p.read(p.PRODUCTION/'motion-catalog.json');phases=['背向自然持劍站姿','抬遠側右肘蓄勢，頭後露出可見刃','右劍過頭蓄力','踏穩啟斬，劍向前方遠離相機','前踏主斬，照深度只露可見刃段','低位隨揮朝遠方，刀刃和護手全部被身體遮住，保持邏輯右手握持，禁止側掃展示','收勢回收遠側右手，左手空','回原背向中立站姿']
    catalog['actions']['atk01']={'source_cells':8,'phases':phases,'times':[90,90,140,65,65,95,110,90],'selected_sources':[0,1,2,3,4,5,6,0],'loop':False}
    p.put(inp/'motion-catalog.json',catalog)
    old=next(v for v in p.read(p.APP/'viewer/catalog.json')['sequences']if v['id']=='ATLAS-V002')['directions']['N']['frames'][0]
    source=relocate(p.APP/'viewer'/old['raw']).resolve();shutil.copyfile(source,inp/'N-appearance-only.png')
    camera=p.read(p.PRODUCTION/'envelope.json');scale=camera['scale'];origin=np.array(camera['origin']);sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('retained_surface_renderer',inp/'renderer.py');renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
    guide=base/'guides/atk01/N';guide.mkdir(parents=True);atlas=Image.new('RGBA',(1254,1254));lines=Image.new('RGBA',(1254,1254));envelope=[];sources=[]
    views={'N':90,'NE':45,'E':0,'SE':-45,'S':-90,'SW':-135,'W':180,'NW':135}
    for i in range(8):
        mesh_path=relocate(p.ROOT/f'sprite-layer-lab/evidence/experiments/R014/model/F{i+1:02}-mesh.json');joint_path=mesh_path.with_name(f'F{i+1:02}-landmarks.json')
        mesh=p.read(mesh_path)['parts'];joints=p.read(joint_path)['joints'];vertices=np.concatenate([np.array(m['vertices'])for m in mesh])
        p.put(inp/f'world/atk01/F{i+1:02}.json',{'phase':phases[i],'parts':mesh,'joints':joints,'source_mesh_sha256':p.sha(mesh_path),'source_joints_sha256':p.sha(joint_path),'scope':'Complete retained world meshes, depth surface render only; not observed final anatomy'})
        sources.extend([{'path':str(mesh_path),'sha256':p.sha(mesh_path)},{'path':str(joint_path),'sha256':p.sha(joint_path)}])
        for view,yaw in views.items():
            q=renderer.camera_project(vertices,yaw,30)[:,:2]*scale+origin;lo=q.min(0);hi=q.max(0)
            if np.any(lo<10)or np.any(hi>408):raise ValueError('Legacy action envelope outside common418 canvas')
            envelope.append({'frame':i+1,'direction':view,'lo':lo.tolist(),'hi':hi.tolist()})
        rgba,z,ids=renderer.render_triangles(mesh,lambda v:renderer.camera_project(v,90,30),418,scale,origin)
        edge=np.zeros(ids.shape,bool)
        for ax in [0,1]:edge|=(ids>0)&((ids!=np.roll(ids,1,ax))|(ids!=np.roll(ids,-1,ax)))
        rgba[edge]=[30,39,48,255];line=np.zeros_like(rgba);line[ids>0]=[255,255,255,255];line[edge]=[30,39,48,255]
        folder=guide/f'F{i+1:02}';folder.mkdir();Image.fromarray(rgba).save(folder/'volume.png');Image.fromarray(line).save(folder/'lineart.png');np.savez_compressed(folder/'depth-ids.npz',depth=z.astype('float32'),ids=ids)
        atlas.paste(Image.fromarray(rgba),(i%3*418,i//3*418));lines.paste(Image.fromarray(line),(i%3*418,i//3*418))
    atlas.save(guide/'volume-atlas.png');lines.save(guide/'line-atlas.png');p.put(inp/'envelope.json',{'scale':scale,'origin':origin.tolist(),'all_frames_all_eight_views':envelope,'hidden_skeleton_overlay':False})
    p.put(inp/'source-index.json',{'world_sources':sources,'standing_anchor':{'path':str(source),'sha256':p.sha(source)},'renderer_source_sha256':p.sha(inp/'renderer.py')})
    job_id=f'POSE-{round_id}-ATK01-N-A01';job=base/'attempts'/job_id;job.mkdir(parents=True)
    refs=[inp/'identity.png',guide/'volume-atlas.png',inp/'N-appearance-only.png'];packet={'prompt':'UNEXECUTED base before padded surface repair','transparent_background':True,'referenced_image_paths':[str(v)for v in refs]}
    p.put(job/'prompt.txt',packet['prompt']+'\n');p.put(job/'tool-packet.json',packet);p.put(job/'function-call.js','UNEXECUTED base')
    p.put(job/'inputs.json',{'job_id':job_id,'round':round_id,'action':'atk01','direction':'N','references':[{'path':str(v),'sha256':p.sha(v)}for v in refs],'output_path':str(job/'raw.png'),'source_cells':8,'timing_ms':catalog['actions']['atk01']['times'],'selected_sources':[0,1,2,3,4,5,6,0],'loop':False})
    p.put(base/'contract.json',{'id':'POSE-'+round_id+'-N-SURFACE-REPAIR','status':'BOUNDED_PRODUCTION_TRIAL','actions':['atk01'],'directions':['N'],'jobs':[job_id],'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},'stops':['Tool failure/moderation no retry','Known switchhand/facingflip/disjointbody/solidcrosscolumn stop','No artifact or mismatchedhash no export'],'prior_defect':'R005 N/F06 blade displayed as side sweep instead of forward hidden finish','source_production':'Original R014 fullmeshes + retained depthrenderer; fixed commoncamera','requested_role_model':'gpt-6-luna','original_session':p.SESSION,'backing_image_model':'UNKNOWN'})
    p.put(base/'contracts/candidate-v1.json',{'status':'UNEXECUTED_SOURCE_PREP'})
    p.put(base/'WORKFLOW.md','# '+round_id+' N向遮擋修復\n\n2026-12-04｜先保留完整R014世界網格和關節、三角形深度表面與8相位8向包絡；只生成N一張。沒有無條件骨架線覆蓋。原N/F06失敗保留，播放F08copyF01與原生F08分開。原Luna1call/0retry，原Astra預審後才執行。\n')

def prepare(round_id,action,directions,first_map=None,last_map=None):
    if action not in ['move','atk01','atk02','atk03']:raise ValueError('This trial covers move and connected swings only')
    first_map=p.read(first_map)if first_map else{};last_map=p.read(last_map)if last_map else{}
    if action=='atk01':prepare_atk01_n(round_id,directions)
    else:p.prepare(round_id,[action],directions)
    base=relocate(p.APP/'evidence/experiments'/round_id)
    history=base/'history/UNEXECUTED-SQUARE-PREP';history.mkdir(parents=True)
    shutil.copyfile(base/'contracts/candidate-v1.json',history/'candidate-v1.json')
    n=p.read(base/'inputs/motion-catalog.json')['actions'][action]['source_cells']
    phases=p.read(base/'inputs/motion-catalog.json')['actions'][action]['phases']
    for direction in directions:
        job=base/'attempts'/f'POSE-{round_id}-{action.upper()}-{direction}-A01';old=history/direction;old.mkdir()
        for name in ['prompt.txt','tool-packet.json','inputs.json','function-call.js']:shutil.copyfile(job/name,old/name)
        guide=base/f'guides/{action}/{direction}/volume-atlas.png';shutil.copyfile(guide,old/'original-motion-atlas.png')
        first=relocate(Path(first_map[direction]))if direction in first_map else base/'inputs'/f'{direction}-appearance-only.png'
        last=relocate(Path(last_map[direction]))if direction in last_map else first
        anchor=base/'inputs'/f'{direction}-first-anchor.png';shutil.copyfile(first,anchor)
        endpoint=base/'inputs'/f'{direction}-last-anchor.png';shutil.copyfile(last,endpoint)
        target=Image.new('RGBA',(WIDTH,HEIGHT));motion=Image.new('RGBA',(WIDTH,HEIGHT))
        with Image.open(guide)as atlas:
            for i in range(n):
                cell=atlas.crop((i%3*CELL,i//3*CELL,(i%3+1)*CELL,(i//3+1)*CELL))
                motion.paste(cell,(i*CELL,TOP))
                with Image.open(endpoint if action=='atk03'and i==n-1 else anchor)as image:
                    if image.size!=(CELL,CELL):raise ValueError('Exact418fullcanvas anchor needed')
                    target.paste(image,(i*CELL,TOP))
        target.save(guide);motion_path=guide.with_name('motion-volume-atlas.png');motion.save(motion_path)
        intent={'move':'An in-place RUN cycle, alternate anatomical LEFT and RIGHT foot support at cells1and5. Opposite-arm rhythm, clear push-off, flight and landing. Not eight standing variants. No world travel baked into images.',
            'atk01':'The FIRST complete sword practice swing, neutral -> lift right sword overhead -> step and swing forward -> low follow-through -> recovery to neutral. For this BACK N view, F06 blade travels AWAY from camera and is COMPLETELY OCCLUDED by the body in the depth surface: blade ID15 and guard ID16 have ZERO visible pixels. Keep the logical right-hand sword complete but hidden in F06. Do not invent any sideways blade sweep merely to expose a sword. Other phases use their own visible depth, not a blanket all-sword deletion.',
            'atk02':'The SECOND connected practice swing: start from prior low follow-through, redirect into a reverse horizontal sweep, finish in the authored lunge without resetting to idle.',
            'atk03':'The THIRD connected practice swing: continue the preceding reverse sweep, lift sword overhead, swing down decisively, follow through, recover to original neutral.'}[action]
        prompt=f'''Anatomical RIGHT retains ONE straight silver sword throughout; anatomical LEFT stays EMPTY. Create ONE transparent RGBA sprite sheet, requested {WIDTH}x{HEIGHT}, approximately3:1. EXACTLY EIGHT equal-width FULL-HEIGHT COLUMNS, a SINGLE horizontal row. First{n}columns contain ONE complete character each; other columns EMPTY. Do not pack poses into multiple rows.
IDENTITY: {IDENTITY}
CAMERA: {direction}, orthographic pitch30. {VIEWS[direction]}. Keep this camera for the whole strip; torso twist follows phases. Occlusion is real: a hidden far grip is UNKNOWN, never move sword to the near empty hand to reveal it.
REFERENCE1 identity/style only. REFERENCE2 is the full rendered CHARACTER EDIT TARGET repeated in the occupied columns. It owns character SIZE, clothing, fixed root/camera, transparent margins. REFERENCE3 gives DIFFERENT3D ACTION poses in the SAME column order. Change limbs/torso to3D phases while retaining the target's scale; do not keep static copies. The3D figure is a pose reference, not permission to match its blocky rendering or resize final anatomy.
Layout reference: each logical column418wide, fullheight1115. The original418square target/pose canvas is placed at x=column_index*418,y348; top padding348,bottom349. Keep each character at its original target-canvas position/size. No per-column zoom, recentering or aligning head/boot tops. Shared camera/root; actual crouch/lunge changes posture, not body length. Complete arm/hand/sword lengths; draw only depth-visible parts.
ACTION {action}: {intent}
'''+ '\n'.join(f'COLUMN{i+1}: {phase}. RIGHT sword, LEFT empty, natural shoulder/elbow/wrist and grip.'for i,phase in enumerate(phases))+'''
Every limb and blade belongs entirely to its own column. Keep complete boots, hair and blade tips inside the original target canvas with transparent margin, even during the largest pose. Outside character alpha0: no white paper, cast shadows, matte, panels, borders, grid, ground, text, particles, aura or slash trail. Exactly one candidate PNG; no cleaned copy or alternate. Preserve orientation; no mirroring.'''
        packet=p.read(job/'tool-packet.json');packet.update(prompt=prompt,referenced_image_paths=[str(base/'inputs/identity.png'),str(guide),str(motion_path)])
        inputs=p.read(job/'inputs.json');inputs.update(references=[{'path':name,'sha256':p.sha(name)}for name in packet['referenced_image_paths']],grid=[8,1],requested_canvas=[WIDTH,HEIGHT],native_square_cells_required=False,layout='PADDED_EQUAL_COLUMNS',reference_cell=[CELL,CELL],padding={'top':TOP,'bottom':HEIGHT-CELL-TOP},aspect_tolerance=0.02,first_anchor_source={'path':str(first),'sha256':p.sha(first)},last_anchor_source={'path':str(last),'sha256':p.sha(last)})
        pth=lambda name:job/name
        pth('prompt.txt').write_text(prompt+'\n',encoding='utf-8');pth('tool-packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');pth('inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        wrapper='// @exec: {"yield_time_ms":120000,"max_output_tokens":1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(job.name)+',output_hint:result.output_hint??null,result_keys:Object.keys(result)});\ngeneratedImage(result);\n'
        pth('function-call.js').write_text(wrapper,encoding='utf-8')
    builder=base/'inputs/padded-strip-builder.py';shutil.copyfile(__file__,builder)
    contract=p.read(base/'contract.json');contract.update(hypothesis='One horizontal row in an aspect already returned by the builtin may avoid inter-row registration jumps while preserving full rendered size context.',
      changed_factors='Aspect/padding/layout/prompt together; diagnostictrial, no singlefactorcausality claim.',grid=[8,1],requested_canvas=[WIDTH,HEIGHT],native_source_policy='floor(i*W/8)fullheight columns; preserve8nativecolumns and exact reconstruction; righttransparentpadding only to commonceil(W/8). No bbox-based windows.',
      return_gate={'aspect':WIDTH/HEIGHT,'absolute_tolerance':0.02,'minimum_column_width':128,'repack_or_connected_character_across_column':'STOP'},
      common_mapping={'s':'418/ceil(actual_width/8)','translation':[0,-TOP],'coordinates':'Pixel centers u+0.5=s*(x+0.5)+tx; same matrix onALLsources; floor-boundary quantization at most1sourcepixel retained/declared.','purpose':'Predeclared inverse reference-canvas mapping, not per-frame pose fitting','solid_pixels_cropped_limit':0,'record_all_discarded_alpha':True},
      temporal_gate='Inspect full phasecycle/alternatelegs or connected swings, loop/endpoints and absolute head/foot/root profile; camera projection shortening allowed, hidden anatomy UNKNOWN.',builder_sha256=p.sha(builder))
    (base/'contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (base/'WORKFLOW.md').open('a',encoding='utf-8')as f:f.write('\nS03a：上文初始3×3只是未派送準備，已封history。本輪改3344×1115單排8全高欄，原418目標置y348，上/下留白348/349；原圖固定floor欄、重建RGBA、一矩陣還原及出框alpha另驗。先代表2方向，原Astra精確預審前0call。\n')
    files=sorted(f for f in base.rglob('*')if f.is_file()and'history'not in f.relative_to(base).parts and'__pycache__'not in f.parts and f.name!='WORKFLOW.md'and f!=base/'contracts/candidate-v1.json')
    candidate={'status':'AWAITING_ORIGINAL_ASTRA','jobs':contract['jobs'],'budget':contract['budget'],'bound_files':[{'path':lab_relative(f, p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]}
    (base/'contracts/candidate-v1.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'round':round_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'bound_files':len(files),'jobs':contract['jobs'],'image_calls':0}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--round',required=True);a.add_argument('--action',required=True);a.add_argument('--directions',nargs='+',required=True);a.add_argument('--first-map');a.add_argument('--last-map');v=a.parse_args();prepare(v.round,v.action,v.directions,v.first_map,v.last_map)
