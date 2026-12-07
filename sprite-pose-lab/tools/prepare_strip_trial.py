"""Bounded single-row layout trial; backend aspect support is explicitly unknown."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import json
import shutil
from PIL import Image
import motion_production as p


def prepare(round_id,action,direction):
    p.prepare(round_id,[action],[direction])
    base=relocate(p.APP/'evidence/experiments'/round_id);job=base/'attempts'/f'POSE-{round_id}-{action.upper()}-{direction}-A01'
    history=base/'history/BASE-GRID-A01';history.mkdir(parents=True)
    for name in ['prompt.txt','tool-packet.json','inputs.json','function-call.js']:shutil.copyfile(job/name,history/name)
    shutil.copyfile(base/'contracts/candidate-v1.json',history/'candidate-v1.json')
    n=p.read(job/'inputs.json')['source_cells'];template=Image.new('RGBA',(3344,418));motion=Image.new('RGBA',(3344,418))
    source=base/f'guides/{action}/{direction}/volume-atlas.png';shutil.copyfile(source,history/'original-volume-atlas.png')
    first=relocate(p.APP/'evidence/experiments/R019/derived-common-calibration/NW/F06.png')if action=='atk03'and direction=='NW'else base/'inputs'/f'{direction}-appearance-only.png'
    last=relocate(p.APP/'evidence/experiments/R006/exports/NW/raw-cells/F01.png')if action=='atk03'and direction=='NW'else first
    shutil.copyfile(first,base/'inputs/rendered-first-anchor.png');shutil.copyfile(last,base/'inputs/rendered-last-anchor.png')
    cal=p.read(relocate(p.APP/'evidence/experiments/R019/inputs/guide-common-calibration.json'))if action=='atk03'and direction=='NW'else None
    with Image.open(source)as image:
        for i in range(n):
            cell=image.crop((i%3*418,i//3*418,(i%3+1)*418,(i//3+1)*418))
            if cal:
                s=cal['scale'];tx,ty=cal['translation'];cell=cell.transform((418,418),Image.Transform.AFFINE,(1/s,0,-tx/s,0,1/s,-ty/s),Image.Resampling.BICUBIC)
            motion.paste(cell,(i*418,0))
            with Image.open(last if action=='atk03'and i==n-1 else first)as art:template.paste(art,(i*418,0))
    template.save(source);motion_path=source.with_name('motion-strip.png');motion.save(motion_path)
    packet=p.read(job/'tool-packet.json');packet['referenced_image_paths'][2]=str(motion_path)
    phases=p.read(base/'inputs/motion-catalog.json')['actions'][action]['phases']
    intent='Complete overhead finishing swing continuing prior reverse sweep, then recover to original neutral.'if action=='atk03'else'Complete RUN cycle, anatomical left/right alternate support; do not make repeated standing copies.'
    prompt=f'''Create ONE transparent horizontal sprite STRIP, requested canvas3344x418 RGBA. EXACTLY ONE ROW of EIGHT equal418x418 cells. Only first{n}cells occupied; remaining cells empty. No second/third row. Every character keeps exactly the same per-cell size/root; do not repack the strip into a square sheet or normalize row heights.
IDENTITY: same silver-white layered short hair, navy SHORT coat with pale-gray edging, gray shoulder armor and bracers, brown belt, dark trousers and rounded boots. Clean dark outlines, complete flat fills and two-step cel shading. Anatomical RIGHT retains a straight silver sword, LEFT stays empty. Natural wrist/finger grip, no mirrored hands, no deformed joints. Camera {direction}, fixed orthographic pitch30, as target.
Ref1 supplies character identity only. Ref2 is the full rendered2D EDIT TARGET in ALL occupied cells, fixing head/torso/boot size, margins, camera and root. Ref3 supplies the full DIFFERENT ACTION POSES in matching cell order. CHANGE limbs/torso to these phases while retaining the target's scale and absolute cell layout. Do not leave six static copies and do not move/resize the whole character independently per cell. A crouch or lunge changes limb/body posture, not anatomical length.
ACTION {action}: {intent}
'''+ '\n'.join(f'CELL{i+1}: {phase}.'for i,phase in enumerate(phases))+f'''
For atk03 the rendered first cell is the actual preceding swing endpoint and the last occupied cell is the canonical rest. Preserve these endpoints and connect through the middle poses. Correct body occlusion may hide a far grip; never move the weapon to the empty near hand to make it visible.
All parts stay inside each fixed cell with transparent margins. Outside characters alpha must be0, including every unused cell: no white paper, matte, shadows, panel backgrounds, borders, ground, text, guide marks, glow or trails. Exactly one candidate PNG. Native dimensions will be measured; no alternate images or cleaned copy.'''
    packet['prompt']=prompt
    (job/'prompt.txt').write_text(prompt+'\n',encoding='utf-8');(job/'tool-packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    inputs=p.read(job/'inputs.json');inputs.update(references=[{'path':name,'sha256':p.sha(name)}for name in packet['referenced_image_paths']],grid=[8,1],requested_canvas=[3344,418],native_square_cells_required=True,guide_role='Rendered all-cell strip target; independent3D motion strip. Native aspect capability unknown until returned.')
    (job/'inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    wrapper='// @exec: {"yield_time_ms": 120000, "max_output_tokens": 1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(job.name)+',output_hint:result.output_hint??null,result_keys:Object.keys(result)});\ngeneratedImage(result);\n'
    (job/'function-call.js').write_text(wrapper,encoding='utf-8')
    builder=base/'inputs/strip-context-builder.py';shutil.copyfile(__file__,builder)
    contract=p.read(base/'contract.json');contract.update(hypothesis='A single-row rendered target may avoid inter-row placement jumps observed in3x3 action sheets.',
        comparison_limit='Layout, aspect and rendered context change together; not a pure single-factor AB. Backend support/effective resolution unknown.',
        dimension_policy='Measure actual dimensions; require width divisible by8 AND native cellwidth==fullheight for the declared square-cell strip. If unsupported retain whole raw/layout failure, no guessed extraction or moved windows.',
        grid=[8,1],requested_canvas=[3344,418],final_policy='Whole sheet model output; no per-frame registration, crop guessing, anatomy shortening or copying final endpoint pixels.',context_builder_sha256=p.sha(builder))
    (base/'contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    files=sorted(f for f in base.rglob('*')if f.is_file()and'history'not in f.relative_to(base).parts and f.name!='WORKFLOW.md'and f!=base/'contracts/candidate-v1.json')
    candidate={'status':'AWAITING_ORIGINAL_ASTRA','jobs':contract['jobs'],'budget':contract['budget'],'bound_files':[{'path':lab_relative(f, p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]}
    (base/'contracts/candidate-v1.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'strip_round':round_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'bound_files':len(files),'requested_canvas':[3344,418],'actual_backend_capability':'UNKNOWN','calls':0}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--round',required=True);parser.add_argument('--action',required=True);parser.add_argument('--direction',required=True)
    a=parser.parse_args();prepare(a.round,a.action,a.direction)
