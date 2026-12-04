"""R031+ trial: preserve rendered scale context in a declared 3:1 column sheet."""
from pathlib import Path
import argparse
import json
import shutil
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

def prepare(round_id,action,directions,first_map=None,last_map=None):
    if action not in ['move','atk02','atk03']:raise ValueError('This trial covers move and connected swings only')
    first_map=p.read(first_map)if first_map else{};last_map=p.read(last_map)if last_map else{}
    p.prepare(round_id,[action],directions);base=p.APP/'evidence/experiments'/round_id
    history=base/'history/UNEXECUTED-SQUARE-PREP';history.mkdir(parents=True)
    shutil.copyfile(base/'contracts/candidate-v1.json',history/'candidate-v1.json')
    n=p.read(base/'inputs/motion-catalog.json')['actions'][action]['source_cells']
    phases=p.read(base/'inputs/motion-catalog.json')['actions'][action]['phases']
    for direction in directions:
        job=base/'attempts'/f'POSE-{round_id}-{action.upper()}-{direction}-A01';old=history/direction;old.mkdir()
        for name in ['prompt.txt','tool-packet.json','inputs.json','function-call.js']:shutil.copyfile(job/name,old/name)
        guide=base/f'guides/{action}/{direction}/volume-atlas.png';shutil.copyfile(guide,old/'original-motion-atlas.png')
        first=Path(first_map[direction])if direction in first_map else base/'inputs'/f'{direction}-appearance-only.png'
        last=Path(last_map[direction])if direction in last_map else first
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
    candidate={'status':'AWAITING_ORIGINAL_ASTRA','jobs':contract['jobs'],'budget':contract['budget'],'bound_files':[{'path':f.relative_to(p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]}
    (base/'contracts/candidate-v1.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'round':round_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'bound_files':len(files),'jobs':contract['jobs'],'image_calls':0}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--round',required=True);a.add_argument('--action',required=True);a.add_argument('--directions',nargs='+',required=True);a.add_argument('--first-map');a.add_argument('--last-map');v=a.parse_args();prepare(v.round,v.action,v.directions,v.first_map,v.last_map)
