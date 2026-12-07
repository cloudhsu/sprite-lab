"""Prepare whole-character edits from rendered full-cell layout context.

Only reference composition changes: all final character pixels still come
from the original Luna's built-in generation; no final layer patching.
"""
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


def prepare(round_id,action,directions):
    p.prepare(round_id,[action],directions)
    base=relocate(p.APP/'evidence/experiments'/round_id)
    history=base/'history/BASE-CONTEXT-A01';history.mkdir(parents=True)
    shutil.copyfile(base/'contracts/candidate-v1.json',history/'candidate-v1.json')
    n=p.read(base/'inputs/motion-catalog.json')['actions'][action]['source_cells']
    builder=base/'inputs/template-context-builder.py';shutil.copyfile(__file__,builder)
    for direction in directions:
        job=base/'attempts'/f'POSE-{round_id}-{action.upper()}-{direction}-A01';old=history/direction;old.mkdir()
        for name in ['prompt.txt','tool-packet.json','inputs.json','function-call.js']:shutil.copyfile(job/name,old/name)
        guide=base/f'guides/{action}/{direction}/volume-atlas.png';shutil.copyfile(guide,old/'volume-atlas.png')
        motion=guide.with_name('motion-volume-atlas.png');shutil.copyfile(guide,motion)
        anchor=base/'inputs'/f'{direction}-appearance-only.png'
        with Image.open(anchor)as art:
            if art.size!=(418,418):raise ValueError('Exact full-cell418 reference required')
            canvas=Image.new('RGBA',(1254,1254))
            for i in range(n):canvas.paste(art,((i%3)*418,(i//3)*418))
            canvas.save(guide)
        packet=p.read(job/'tool-packet.json');packet['referenced_image_paths'][2]=str(motion)
        if action=='idle':
            canonical=p.read(relocate(p.APP/'evidence/experiments/R020/attempts/POSE-R020-IDLE-NW-A01/tool-packet.json'))['prompt']
            prompt=canonical.replace('NW fixed view exactly as Reference2.',direction+' fixed view exactly as Reference2.')
        else:
            prompt=packet['prompt']
            old_role="REFERENCE ROLES: Reference1 gives character identity and 2D rendering only, not its pose or facing. Reference2 is the EXACT new action, camera, fixed cell layout and absolute placement from depth-tested3D. Reference3 supplies target-view costume/facing context ONLY, not poses. Follow reference2 for EVERY phase, empty cells and body placement; do not copy previous poses from references1/3. Do not enlarge the figures to fill the cells, recenter, mirror, crop or zoom individual figures."
            new_role="REFERENCE ROLES: Reference1 gives identity/rendering only, not its lunge or facing. Reference2 is the full-cell rendered CHARACTER EDIT TARGET repeated into the declared cells, supplying exact head/torso/boot SIZE, costume, fixed camera/root and transparent margins. Reference3 supplies the COMPLETE NEW3D ACTION phases in matching cell order. CHANGE the target's limbs and torso poses to Reference3; do not keep the repeated standing poses. Preserve character proportions and global size from Reference2, while allowing the crouch/lunge/gait internal movements shown in Reference3. Every cell is a different phase of ONE movement, not a new framing. Do not enlarge to fill the cell, mirror, recenter, zoom or shift crop windows. Both the complete body and all visible sword pieces must fit the original418cell with clear margins."
            if old_role not in prompt:raise ValueError('Unexpected old role text; review before changing prompt')
            prompt=prompt.replace(old_role,new_role)
            prompt+='\nThe repeated rendered target is an IDENTITY/SCALE/PLACEMENT constraint, NOT a request for static copies. Produce the authored new motion in EVERY occupied cell using Reference3. No normalizing all figures to maximum cell height: keep the target small with the same empty space. Never clip boots, hair, or blade into neighboring cells.'
        packet['prompt']=prompt
        (job/'prompt.txt').write_text(prompt+'\n',encoding='utf-8');(job/'tool-packet.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        inputs=p.read(job/'inputs.json');inputs['references']=[{'path':name,'sha256':p.sha(name)}for name in packet['referenced_image_paths']]
        inputs['guide_role']='Rendered whole-cell placement template; motion-volume-atlas.png is the separate3D pose source. Final output is new whole-character generation.'
        (job/'inputs.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        wrapper='// @exec: {"yield_time_ms": 120000, "max_output_tokens": 1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(job.name)+',output_hint:result.output_hint??null,result_keys:Object.keys(result)});\ngeneratedImage(result);\n'
        (job/'function-call.js').write_text(wrapper,encoding='utf-8')
    contract=p.read(base/'contract.json');contract.update(generation_context='Rendered full-cell character placement/identity template in ref2; actual3D motion atlas in ref3. Final sprites remain new model outputs, no hidden final compositing.',
        hypothesis='Rendered scale/margin context may reduce the body enlargement/crop failure observed in3D-only R012/R014.',
        trial_limit='Not a fresh single-factor AB; context role and prompt specificity both change. Each raw remains one model sample; foot stability, motion and visible anatomy still reviewed.',
        context_builder_sha256=p.sha(builder))
    (base/'contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    files=sorted(f for f in base.rglob('*')if f.is_file()and'history'not in f.relative_to(base).parts and f.name!='WORKFLOW.md'and f!=base/'contracts/candidate-v1.json')
    candidate={'status':'AWAITING_ORIGINAL_ASTRA','jobs':contract['jobs'],'budget':contract['budget'],
               'bound_files':[{'path':lab_relative(f, p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]}
    (base/'contracts/candidate-v1.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'template_round':round_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'jobs':contract['jobs'],'bound_files':len(files),'model_calls':0}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--round',required=True);parser.add_argument('--action',required=True);parser.add_argument('--directions',nargs='+',required=True)
    args=parser.parse_args();prepare(args.round,args.action,args.directions)
