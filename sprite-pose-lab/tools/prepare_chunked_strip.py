"""R037: four equal columns per image, retained global phase IDs and shared inverse."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse,json,shutil
from PIL import Image
import motion_production as p
from prepare_padded_strip import IDENTITY,VIEWS

def prepare(round_id,direction,parts=None,anchor_override=None,reuse_first=None):
    parts=parts or['PART1','PART2']
    if not parts or len(parts)!=len(set(parts))or any(x not in ['PART1','PART2']for x in parts):raise ValueError('Invalid parts')
    if reuse_first and parts!=['PART2']:raise ValueError('Reused first half requires only PART2 generation')
    if parts==['PART2']and not reuse_first:raise ValueError('PART2 needs an explicitly retained first half')
    base=relocate(p.APP/'evidence/experiments'/round_id)
    if base.exists():raise ValueError('Retain existing experiment')
    base.mkdir(parents=True);inp=base/'inputs';inp.mkdir()
    source=relocate(p.APP/'evidence/experiments/R031');catalog=p.read(source/'inputs/motion-catalog.json');motion=catalog['actions']['move']
    for name in ['identity.png','motion-catalog.json','exporter.py','envelope.json','producer.py']:
        shutil.copyfile(source/'inputs'/name,inp/name)
    anchor_source=relocate(Path(anchor_override)).resolve()if anchor_override else source/'inputs'/f'{direction}-first-anchor.png';anchor=inp/f'{direction}-first-anchor.png';shutil.copyfile(anchor_source,anchor)
    for name,src in [('padded-core.py',p.APP/'tools/process_padded_strip.py'),('processor.py',p.APP/'tools/process_chunked_strip.py'),('builder.py',relocate(Path(__file__)))]:shutil.copyfile(src,inp/name)
    rows=[{'source':str(anchor_source),'destination':str(anchor),'sha256':p.sha(anchor)}]
    for i in range(8):
        src=p.PRODUCTION/f'guides/move/{direction}/F{i+1:02}';dest=base/f'guides/move/{direction}/F{i+1:02}';shutil.copytree(src,dest)
        world=p.PRODUCTION/f'world/move/F{i+1:02}.json';target=inp/f'world/move/F{i+1:02}.json';target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(world,target)
        rows.append({'source':str(world),'destination':str(target),'sha256':p.sha(target)})
    width,height,cell,top=1672,558,418,70;jobs=[]
    visibility='In this E view, the near RIGHT hand carries the sword and the far LEFT hand stays empty. Draw only the visible portions of each limb and weapon.'if direction=='E'else'Draw only visible portions of each named limb and weapon. Keep any hidden component hidden; never relocate it onto another limb.'
    pose_role='Change limbs/torso to the3D action; do not copy the repeated reference pose. The repeated rendered reference is GLOBALF01; GLOBALF05 must switch to RIGHT-foot contact per Reference3, not repeat the same raised-leg arrangement.'if anchor_override else'Change limbs/torso to the3D action; do not copy4standing poses.'
    for part,indices in [('PART1',list(range(4))),('PART2',list(range(4,8)))]:
        if part not in parts:continue
        folder=base/f'guides/move/{direction}/{part}';folder.mkdir();target=Image.new('RGBA',(width,height));guide=Image.new('RGBA',(width,height))
        with Image.open(anchor)as image:
            if image.size!=(418,418)or image.mode!='RGBA':raise ValueError('Full418RGBA anchor required')
            for local,global_i in enumerate(indices):
                target.paste(image,(local*cell,top))
                with Image.open(base/f'guides/move/{direction}/F{global_i+1:02}/volume.png')as pose:guide.paste(pose,(local*cell,top))
        target.save(folder/'target.png');guide.save(folder/'motion.png')
        job_id=f'POSE-{round_id}-MOVE-{direction}-{part}-A01';job=base/'attempts'/job_id;job.mkdir(parents=True)
        prompt=f'''Anatomical RIGHT keeps ONE straight silver sword; anatomical LEFT is EMPTY. {IDENTITY}
Create ONE transparent RGBA character sheet requested1672x558, approximately3:1. EXACTLY FOUR equal-width FULL-HEIGHT COLUMNS in one horizontal row. One complete character per column, no other figures or rows. No text or grid.
CAMERA: {direction}, orthographic pitch30. {VIEWS[direction]}. Retain direction, character proportions and handedness; no mirroring.
REFERENCE1 identity/rendering only. REFERENCE2 full418canvas rendered character repeated in4columns: absolute SIZE/root, costume and transparent margins. REFERENCE3 the retained3D movement phases in the SAME columns. {pose_role} Full arm/hand/sword lengths exist, but draw only visible depth-tested surfaces. {visibility}
Layout: logical column width418, fullheight558. The original418x418 pose/target canvas is at x=local_column_index*418,y70, with70transparent pixels above/below. Preserve its absolute scale and placement. No per-column zoom, bounding-box fitting, recentering, head-top or boot-bottom alignment.
ACTION: in-place RUN, world travel owned by runtime. This image is {part} of ONE8phase cycle, GLOBAL frames {indices[0]+1} through {indices[-1]+1}; do not restart the cycle. Left/right foot support alternate, with opposite-arm rhythm, push-off, swing and landing. Frame1 LEFT contact, frame5 RIGHT contact. Follow each actual3D phase.
'''+ '\n'.join(f'LOCAL COLUMN{k+1} = GLOBAL F{i+1:02}: {motion["phases"][i]}. RIGHT sword, LEFT empty.'for k,i in enumerate(indices))+'''
Every complete boot, arm, head and visible blade tip must remain INSIDE its own column and original418pose canvas with clear transparent margins. No crossing into adjacent figures. Outside character alpha0: no paper, checkerboard, ground, shadow, matte, panels, separators, particles, trails, effects or3D rendering. One raw PNG, no cleaned version or alternates.'''
        refs=[inp/'identity.png',folder/'target.png',folder/'motion.png'];packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(r)for r in refs]}
        inputs={'job_id':job_id,'round':round_id,'action':'move','direction':direction,'part':part,'layout':'CHUNKED_EQUAL_COLUMNS',
            'grid':[4,1],'requested_canvas':[width,height],'padding':{'top':top,'bottom':top},'source_frame_indices':indices,
            'source_cells':4,'selected_sources':list(range(4)),'timing_ms':[motion['times'][i]for i in indices],'loop':False,
            'full_source_cells':8,'full_timings_ms':motion['times'],'full_selected_sources':motion['selected_sources'],
            'references':[{'path':str(r),'sha256':p.sha(r)}for r in refs],'output_path':str(job/'raw.png')}
        p.put(job/'inputs.json',inputs);p.put(job/'prompt.txt',prompt+'\n');p.put(job/'tool-packet.json',packet)
        p.put(job/'function-call.js','// @exec: {"yield_time_ms":120000,"max_output_tokens":1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(job_id)+',output_hint:result.output_hint,image_calls:1});\ngeneratedImage(result);\n');jobs.append(job_id)
    if reuse_first:
        parent=relocate(Path(reuse_first)).resolve();old=parent/f'parts/{direction}/PART1';dest=base/f'parts/{direction}/PART1'
        if not lab_contains(parent, relocate(p.APP/'evidence/experiments').resolve())or p.read(old/'receipt.json')['status']!='PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING':raise ValueError('Invalid retained first half')
        shutil.copytree(old,dest)
        p.put(dest/'source-origin.json',{'source_base':str(parent),'source_receipt':str(old/'receipt.json'),'source_receipt_sha256':p.sha(old/'receipt.json'),'reuse_only_no_new_image_call':True})
    p.put(inp/'source-index.json',{'sources':rows,'reused_first_base':str(relocate(Path(reuse_first)).resolve())if reuse_first else None,
        'anchor_changed_from_standing':bool(anchor_override),'prior_failures':'R0318cols clipping; R0372image body-scale jump. Failed raws never used as final art.'})
    p.put(base/'contract.json',{'id':f'POSE-{round_id}-FOUR-COLUMN-TRIAL','status':'BOUNDED_PRODUCTION_TRIAL','actions':['move'],'directions':[direction],
        'jobs':jobs,'budget':{'total_image_calls':len(jobs),'per_job':1,'automatic_retry':0,'repair_calls':0},
        'fixed':['MOTION002 full3D world phases and common418camera/root',('R031identity and retainedPART1raw/transform unchanged'if anchor_override else'R031 same identity and full rendered anchor'),'Same original Luna tool/session'],
        'changed':(['Rendered target from retained PART1F01 plus explicitpose-role sentence; oneinput-contextcandidate, not purecausalAB']if anchor_override else['8columns→4columns per image','Padding348/349→70/70','Two image contexts with explicit global phases; no singlefactor causal claim']),
        'return_gate':{'aspect':width/height,'absolute_tolerance':0.02,'minimum_column_width':256},
        'native_source_policy':'floor(i*W/4) fullheight columns, exactRGBA reconstruction, transparent right padding toceil(W/4) only',
        'mapping':{'scale':'418/ceil(actual_width/4)','translation':[0,-70],'pixel_center_rule':'u+0.5=s*(x+0.5); v+0.5=s*(y+0.5)-70','same_matrix_all8':True},
        'stops':['PART1 any confirmed solid crosscolumn, solid mapping loss, facingflip, hand transfer or broken joint: STOP before PART2',
                 'Tool/loader failure: record and stop,0retry','PART2 actual dimensions/matrix differ: retain sources, no assembledclip',
                 'PART1/2 joinF04→F05 and loopF08→F01 must be visually reviewed; no independent chunk/frame fitting'],
        'part_gate':'Zero alpha>=128 mapping loss and columnedge pixels; record every lower-alpha loss; AI review required beforePART2',
        'assembly_policy':'Keep both originalraws and8nativecolumns. Only after pairgate combine8derived418frames,85ms each680msloop; joinedrawpreview labeled derived, never called one original image.',
        'processor_snapshot_sha256':p.sha(inp/'processor.py'),'core_snapshot_sha256':p.sha(inp/'padded-core.py'),
        'requested_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN','original_session':p.SESSION})
    if anchor_override:
        p.put(base/'inputs/context-delta.json',{'rendered_anchor_source':str(anchor_source),'rendered_anchor_sha256':p.sha(anchor_source),
          'reused_first_base':str(relocate(Path(reuse_first)).resolve())if reuse_first else None,'new_image_jobs':jobs,
          'fixed':['Identity image bytes','3Dtarget5to8','camera/timing/fixedinverse and gates','Original Luna session/tool'],
          'changed':['Reference2 rendered context now comes from first generated half','One reference-role sentence tells model not to copyF01 leg support'],
          'comparison':'R037 original FAIL stays; borrowed PART1 is not an independent new sample. NewB needs exact same2170x725 as retainedA.'})
    if anchor_override:
        workflow=f'# {round_id}：借前半實圖作後半上下文\n\n2026-12-07｜root整合、原Luna產圖、原Astra唯讀覆核；作者尚未驗收。\n\nS01：R037兩張同尺寸／映射且保住靴刃，但4→5、8→1跨來源時人物大小跳。原FAIL保留，本輪不重產前半。\n\nS02：逐位元借用R037PART1；將其F01完整418人物原樣貼四欄y70，作新PART2的大小／畫法上下文。3D5–8、相機、identity、85ms與共同映射不變；同時明示不複製F01支撐腳，因此是上下文＋角色文字一個組合候選，不作純單因素因果。\n\nS03：只準備PART2一個新job、1call/0retry；前半不是新增獨立樣本。新回圖必同2170×725並零實色裁失／欄邊，再逐接點和腿交替審查。精確預審前0call。\n'
    else:
        workflow=f'# {round_id}：四欄兩張跑步小試\n\n2026-12-07｜root整合、原Luna產圖、原Astra唯讀覆核；作者尚未驗收。\n\nS01：R031 E的8全高欄會裁腳且後靴跨欄，停止擴向。本輪保留原3D／相機與人物參照，改每張4欄、兩張明列global F01–04與F05–08。版型／留白／上下文同時改，不當單因素因果。\n\nS02：兩張共用原418座標與同一事前映射，保留完整原圖與欄；首張不合格不產第二張。預先鎖定零實色排出／跨欄、兩張尺寸相同、接點及循環審查。\n\nS03：新prompt／有序refs／hash、欄窗、來源世界姿勢與processor/core快照已保存。精確預審前0call；先只准PART1，PART2另需首張結果覆核。\n'
    p.put(base/'WORKFLOW.md',workflow)
    files=sorted(f for f in base.rglob('*')if f.is_file()and f.name!='WORKFLOW.md')
    p.put(base/'contracts/candidate-v1.json',{'status':'AWAITING_ORIGINAL_ASTRA','jobs':jobs,'budget':p.read(base/'contract.json')['budget'],
        'bound_files':[{'path':lab_relative(f, p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]})
    print(json.dumps({'round':round_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'bound_files':len(files),'jobs':jobs,'image_calls':0}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--round',required=True);a.add_argument('--direction',required=True);a.add_argument('--parts',nargs='+',choices=['PART1','PART2']);a.add_argument('--anchor');a.add_argument('--reuse-first');v=a.parse_args();prepare(v.round,v.direction,v.parts,v.anchor,v.reuse_first)
