"""Prepare bounded dispatch controls; never call a model or edit the hold."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
FRAMES = ['F04', 'F06', 'F01', 'F03', 'F02', 'F07']


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode() if not isinstance(value, str) else value.encode()
    if path.exists() and path.read_bytes() != data:
        raise ValueError('Refusing changed existing file: '+str(path))
    path.write_bytes(data)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


old = BASE.parent/'R001'
guard = (old/'dispatch.py').read_text(encoding='utf-8')
guard = guard.replace("JOBS = {arm: f'POSE-R001-SE-F05-{arm}-A01' for arm in ['A', 'B']}",
                      "JOBS = {arm: f'POSE-R002-SE-{arm}-A01' for arm in ['F04','F06','F01','F03','F02','F07']}")
guard = guard.replace("'total_image_calls': 2", "'total_image_calls': 6")
save(BASE/'dispatch.py', guard)
tests = (old/'test_dispatch.py').read_text(encoding='utf-8')
tests = tests.replace('R001','R002').replace('r001','r002').replace("JOBS['A']", "JOBS['F04']").replace("validate('A'", "validate('F04'")
tests = tests.replace("'total_image_calls':2", "'total_image_calls':6")
save(BASE/'test_dispatch.py', tests)
contract = {
 'id':'POSE-R002-CONTRACT-v1', 'lab_id':'pose','action':'atk01','direction':'SE',
 'research_type':'SEQUENTIAL_PRODUCTION_FEASIBILITY_NOT_MATCHED_CAUSAL_AB',
 'hypothesis':'Owner-selected B appearance and per-phase skeleton+volume context can form a readable full action without repainting accepted F05.',
 'owner_source':'inputs/owner-binding.json',
 'owner_scope':'A and B art/natural pose/palms accepted; B preferred for bent weapon arm. Only original F05 accepted, no animation acceptance yet.',
 'full_scope':'atk01 eight directions: SE first, then N NE E S SW W NW; other directions need separate reviewed budgets.',
 'fixed':['exact B F05 pixels','whole-canvas 1254 square','orthographic SE camera','runtime owns world displacement','same identity','right-hand sword','left empty'],
 'varied':['six action phases and phase-specific guide/prompt; exploratory sequence, not isolated causal test'],
 'budget':{'total_image_calls':6,'per_job':1,'automatic_retry':0,'repair_calls':0},
 'batch_limit':2,'dispatch_batches':[['F04','F06'],['F01','F03'],['F02','F07']],
 'exposures':['F01','F02','F03','F04','F05','F06','F07','F08'],
 'duration_ms':[90,90,140,65,65,95,110,90], 'total_ms':745,
 'F05':'Exact byte copy of inputs/anchor-B-F05.png; no redraw/recenter/scale',
 'F08':'Exact byte copy of newly generated F01; 8 exposures / 7 unique contents / 6 new calls',
 'playback':'one-shot stops F08; diagnostic loop explicitly separate',
 'checks':{
  'native':'Measure canvas/mode/alpha; run native edge-clip,stray-fragment,matte-residue,edge-fringe and review every flag on light/dark backgrounds.',
  'visual':'For each new image independently review right sword/left empty, palm evidence or UNKNOWN, shoulder-elbow-wrist, grip, blade-hilt axis, left/right boots, style and no guide leakage.',
  'placement':'Fixed-canvas raw comparisons only; projected Rwrist is grip proxy, not anatomical wrist. Hidden bones and foreshortened axes UNKNOWN; no proxy backfill.',
  'sequence':'Read F04-F05-F06 first; action phase, right elbow flexion, natural left-hand flow, torso, stepping/contact, scale/root drift and recovery; no recentering or rescaling to pass.',
  'acceptance':'Mechanical status, AI visual findings and owner acceptance recorded separately; new images and animation remain NOT_REVIEWED by owner.'},
 'stops':['moderation stops all not-started jobs, no retry or prompt alteration','hash/role/destination mismatch','ambiguous artifact mapping','critical adjacent-phase failure pauses expansion for recorded redesign','six calls exhausted'],
 'roles':{'luna_session':'01a1ec7e-b958-7c41-a61c-63f19eba1669','requested_model':'gpt-6-luna','backing_image_model':'UNKNOWN','reviewer':'existing /root/astra_art_review'},
 'hold':'Layer paused and shared hold stays active; only six pose allowances, restore exact parent bytes after completion/failure.'}
save(BASE/'contract.json',contract)
for frame in FRAMES:
    job='POSE-R002-SE-'+frame+'-A01'
    wrapper='''// @exec: {"yield_time_ms":120000,"max_output_tokens":700}
const checked=await tools.exec_command({cmd:"python -X utf8 dispatch.py --arm FRAME --claim",workdir:String.raw`D:\Cloud\sprite-lab\sprite-pose-lab\evidence\experiments\R002`,login:false,sandbox_permissions:"require_escalated",justification:"One reviewed pose job, no retries.",max_output_tokens:5000});
if(checked.exit_code!==0)throw new Error("Guard failed; no image call");
const packet=JSON.parse(checked.output);
const result=await tools.image_gen__imagegen(packet);
store("JOB_exact_result",result);
text({job_id:"JOB",output_hint:result.output_hint??null,result_keys:Object.keys(result)});
generatedImage(result);
'''.replace('FRAME',frame).replace('JOB',job)
    save(BASE/'attempts'/job/'function-call.js',wrapper)
for number,frames in enumerate(contract['dispatch_batches'],1):
    # Each independent result retains its own job id, output_hint and session store key.
    wrapper='''// @exec: {"yield_time_ms":120000,"max_output_tokens":1400}
const frames=FRAMES;
const settled=await Promise.allSettled(frames.map(async frame=>{
 const job="POSE-R002-SE-"+frame+"-A01";
 const checked=await tools.exec_command({cmd:"python -X utf8 dispatch.py --arm "+frame+" --claim",workdir:String.raw`D:\Cloud\sprite-lab\sprite-pose-lab\evidence\experiments\R002`,login:false,sandbox_permissions:"require_escalated",justification:"One reviewed pose job per named request, no retries.",max_output_tokens:5000});
 if(checked.exit_code!==0)throw new Error(job+":guard failed; no image call");
 const packet=JSON.parse(checked.output);
 try{
  const result=await tools.image_gen__imagegen(packet);
  store(job+"_exact_result",result);
  text({job_id:job,output_hint:result.output_hint??null,result_keys:Object.keys(result)});
  generatedImage(result);
  return {job_id:job,state:"IMAGE_RETURNED"};
 }catch(error){store(job+"_error",String(error));text({job_id:job,state:"ERROR_NO_AUTOMATIC_RETRY",error:String(error)});throw error;}
}));
text(settled.map((r,i)=>({frame:frames[i],status:r.status,...(r.status==="fulfilled"?r.value:{error:String(r.reason)})})));
'''.replace('FRAMES',json.dumps(frames))
    save(BASE/'contracts'/f'batch-{number:02}.js',wrapper)
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_dispatch.py'],cwd=BASE,capture_output=True,text=True)
save(BASE/'checks/guard-unittest.json',{'command':'python -X utf8 -m unittest -v test_dispatch.py','exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr})
if run.returncode:raise RuntimeError(run.stderr)
bound=[p for p in BASE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['preflight-candidate.json','preflight-v1.json']]
proof={'id':'POSE-R002-PREFLIGHT-v1','status':'AWAITING_EXACT_ASTRA_REVIEW','budget':contract['budget'],
 'session_id':contract['roles']['luna_session'],'job_ids':['POSE-R002-SE-'+f+'-A01' for f in FRAMES],
 'max_concurrent_calls':2,'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(bound)],
 'parent_hold_before_sha256':sha(BASE/'inputs/parent-hold-before.json'),'guard_tests':8,
 'scope':'Only six new SE phases; exact accepted B F05 reused, F08 reuses F01; layer paused; other directions not yet allowed.'}
save(BASE/'contracts/preflight-candidate.json',proof)
print(json.dumps({'bound_files':len(bound),'guard_tests':8,'candidate_sha256':sha(BASE/'contracts/preflight-candidate.json')}))
