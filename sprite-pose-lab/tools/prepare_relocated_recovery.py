"""New job for a proven zero-image preflight failure; reuse the current guard."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse,hashlib,json,shutil
import motion_production as p

def prepare(round_id,source_round,source_id):
    source=relocate(p.APP/'evidence/experiments'/source_round)
    old=source/'attempts'/source_id
    review=p.read(old/'preimage-review-A02.json')
    if review['status']!='ORIGINAL_ASTRA_REVIEWED_PREIMAGE_ONLY'or review['image_calls']!=0:raise ValueError('No reviewed unused allowance')
    if any((old/n).exists()for n in ['raw.png','gui-result.json']):raise ValueError('Source already generated')
    failed=p.read(old/'preimage-classification-A01.json')
    if failed['input_sha256']!=review['input_sha256']or failed['output_sha256']!=review['output_sha256']:raise ValueError('Changed failure binding')
    if p.sha(old/'preimage-wrapper-A01.js')!=review['input_sha256']:raise ValueError('Changed failed program')
    out=p.read(old/'preimage-wrapper-result-A01.json')
    if hashlib.sha256(json.dumps(out,ensure_ascii=False,sort_keys=True).encode()).hexdigest()!=review['output_sha256']:raise ValueError('Changed failed tool output')
    if source_id in p.read(p.HOLD)['allowed_trial_jobs']:raise ValueError('Source allowance still active')
    base=relocate(p.APP/'evidence/experiments'/round_id)
    if base.exists():raise ValueError('Preserve existing experiment')
    base.mkdir(parents=True)
    old_inputs=p.read(old/'inputs.json');old_packet=p.read(old/'tool-packet.json')
    new_id=source_id.replace(source_round,round_id,1);job=base/'attempts'/new_id;job.mkdir(parents=True)
    refs=[];rows=[]
    for before in old_inputs['references']:
        src=relocate(Path(before['path'])).resolve()
        if not lab_contains(src, relocate(source).resolve())or p.sha(src)!=before['sha256']:raise ValueError('Source reference changed')
        dest=base/lab_relative(src, relocate(source).resolve());dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
        refs.append(str(dest));rows.append({'source':str(src),'destination':str(dest),'sha256':p.sha(dest),'byte_identical':src.read_bytes()==dest.read_bytes()})
    for name in ['motion-catalog.json','exporter.py','envelope.json']:
        dest=base/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/'inputs'/name,dest)
    shutil.copyfile(p.__file__,base/'inputs/producer.py')
    line=source/f'guides/{old_inputs["action"]}/{old_inputs["direction"]}/line-atlas.png'
    shutil.copyfile(line,base/lab_relative(line, source))
    shutil.copyfile(old/'tool-packet.json',base/'inputs/original-packet.json')
    shutil.copyfile(__file__,base/'inputs/recovery-preparer.py')
    packet={**old_packet,'referenced_image_paths':refs}
    inputs={**old_inputs,'job_id':new_id,'round':round_id,'output_path':str(job/'raw.png'),
            'references':[{'path':r['destination'],'sha256':r['sha256']}for r in rows],
            'source_preimage_job':source_id,'source_preimage_round':source_round}
    p.put(job/'inputs.json',inputs);p.put(job/'tool-packet.json',packet);p.put(job/'prompt.txt',packet['prompt']+'\n')
    p.put(job/'function-call.js','// @exec: {"yield_time_ms":120000,"max_output_tokens":1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(new_id)+',output_hint:result.output_hint,image_calls:1});\ngeneratedImage(result);\n')
    p.put(base/'inputs/equivalence.json',{'source_job':source_id,'source_preimage_call_id':review['call_id'],
        'source_packet_sha256':p.sha(old/'tool-packet.json'),'preserved_source_packet_sha256':p.sha(base/'inputs/original-packet.json'),
        'actual_packet_sha256':p.sha(job/'tool-packet.json'),'changed_keys':[k for k in packet if packet[k]!=old_packet[k]],
        'prompt_equal':packet['prompt']==old_packet['prompt'],'other_parameters_equal':{k:v for k,v in packet.items()if k!='referenced_image_paths'}=={k:v for k,v in old_packet.items()if k!='referenced_image_paths'},
        'references':rows,'unconsumed_image_allowance':1,'source_claim_sha256':p.sha(old/'call-start.json'),
        'limit':'Same authored image inputs, relocated paths; actual tool packet differs. Not a new comparison or proof of identical backend behavior.'})
    p.put(base/'contract.json',{'id':'POSE-'+round_id+'-RELOCATED-RECOVERY','status':'BOUNDED_PRODUCTION_TRIAL',
        'actions':[inputs['action']],'directions':[inputs['direction']],'jobs':[new_id],
        'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},
        'source_job':source_id,'quota_transfer':'One unused image call from proven preimage failure; old and new jobs never simultaneously allowed.',
        'fixed':['Authored prompt bytes','Ordered reference image bytes','Image tool and original Luna session','Native grid, timing and QC'],
        'changed':['Round/job/destination','Reference filesystem locators only'],
        'stops':['Any loader/tool failure: record and stop without retry','Unclear actual image count or artifact identity: stop','Confirmed hand transfer, facing flip, broken joint or connected cell crossing: no expansion'],
        'backing_image_model':'UNKNOWN','requested_role_model':'gpt-6-luna','original_session':p.SESSION})
    p.put(base/'WORKFLOW.md',f'# {round_id}：受擊E的未用額度恢復\n\n2026-12-07｜root準備、原Luna執行、原Astra覆核；作者尚未驗收。\n\nS01：原{source_id}在第一個await loader throw，已覆核0image/0raw。舊claim／失敗／關閉receipt不改；新job只承接未使用的一次影像額度，沒有重試已執行的影像呼叫。\n\nS02：為沿用現有round-local guard，三ref逐位元組搬存副本，實際packet只變三個路徑字串。原packet SHA另存，prompt與ref順序／影像hash相等；不是整份packet bytes相同，詳inputs/equivalence.json。\n\nS03：字面prompt、三圖、實際packet、wrapper、新目的地及停止條件完成；精確預審前不生成。\n')
    files=sorted(f for f in base.rglob('*')if f.is_file()and f.name!='WORKFLOW.md')
    p.put(base/'contracts/candidate-v1.json',{'status':'AWAITING_ORIGINAL_ASTRA','jobs':[new_id],
        'budget':p.read(base/'contract.json')['budget'],'bound_files':[{'path':lab_relative(f, p.ROOT).as_posix(),'sha256':p.sha(f)}for f in files]})
    print(json.dumps({'round':round_id,'job_id':new_id,'candidate_sha256':p.sha(base/'contracts/candidate-v1.json'),'actual_packet_sha256':p.sha(job/'tool-packet.json'),'bound_files':len(files),'image_calls':0}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--round',required=True);a.add_argument('--source-round',required=True);a.add_argument('--source-job',required=True);v=a.parse_args();prepare(v.round,v.source_round,v.source_job)
