"""Project successor to the frozen R001 invocation wrapper; reuse one Luna session.

The existing Skill provides the CLI contract and mechanical tools, but no round-
agnostic local attempt wrapper. This retains its resume-only behavior and adds
round path validation; old R001 code and outputs remain historical evidence.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import sys,json,subprocess,hashlib
from datetime import datetime,timezone

project=relocate(Path(__file__)).resolve().parents[1]
job=relocate(Path(sys.argv[1])).resolve()
relative=lab_relative(job, relocate(project/'evidence/experiments'))
if len(relative.parts)!=3 or relative.parts[1]!='attempts' or not job.is_dir():
    raise SystemExit('Expected an existing project experiment attempt directory')
hold_path=project/'runtime/generation-hold.json'
if hold_path.exists():
    hold=json.loads(hold_path.read_text(encoding='utf-8'))
    single_trial=hold.get('allowed_trial_jobs',{}).get(job.name)
    trial_allowed=False
    if single_trial:
        proof=relocate(project/single_trial['preflight']).resolve();lab_relative(proof, project)
        trial_allowed=(proof.is_file() and hashlib.sha256(proof.read_bytes()).hexdigest()==single_trial['preflight_sha256'] and
                       json.loads(proof.read_text(encoding='utf-8')).get('status')=='MODEL_TRIAL_ALLOWED')
    if hold.get('active') and not trial_allowed:
        with (job/'control-hold.json').open('x',encoding='utf-8') as stream:
            json.dump({'status':'HELD_BEFORE_TOOL_CALL','call_attempted':False,
                       'recorded_at_utc':datetime.now(timezone.utc).isoformat(),
                       'reason':hold.get('reason'),'source_control':str(hold_path)},stream,ensure_ascii=False,indent=2)
        raise SystemExit('Generation held before tool call: '+str(hold.get('reason')))
registry=json.loads((project/'actors.json').read_text(encoding='utf-8'))['luna']
if not registry.get('session_id'):raise SystemExit('Missing existing Luna session; do not create a replacement')
exe=relocate(Path(r'C:\Users\cloud_hsu\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe'))
authored=(job/'prompt.txt').read_text(encoding='utf-8')
inputs=json.loads((job/'inputs.json').read_text(encoding='utf-8'))
wrapper=('Continue the existing raw-image executor role. Generate exactly ONE raw image using the actual built-in image-generation tool. The image prompt below is authored by the root: submit it verbatim. Inspect only its explicitly supplied image references. Do not reuse previous incorrect hand pictures as anatomy references. No other agents, external paid services, configuration changes, Git changes, cleanup, composition or extra variants. Request genuine transparent output. Save or byte-copy only this exact call result to '+str(job/'raw.png')+'. Preserve all raw pixels, dimensions and alpha. Prefer a tool-returned output_hint/artifact path, never a global/latest PNG. If output-to-call mapping is unknown, report UNKNOWN and stop without another call. Return JSON containing actual_submitted_prompt, tool_call_identity, raw_source, raw_destination, dimensions, alpha, exact_backing_image_model_if_exposed (null if unavailable), and limits. Do not print image base64.\n\nAUTHORED PROMPT (VERBATIM):\n')
destination_guard=('CURRENT ATTEMPT: '+job.name+'\nCURRENT AND ONLY OUTPUT DESTINATION: '+str(job/'raw.png')+'\nNever write any previous attempt or direction. This destination supersedes earlier session destinations. Existing prior raw files are protected.\n\n')
submitted=(destination_guard+wrapper+authored+'\n\nEND CURRENT ATTEMPT '+job.name+'; save only to '+str(job/'raw.png')+'\n').encode('utf-8')
with (job/'submitted-wrapper.txt').open('xb') as stream:stream.write(submitted)
argv=[str(exe),'exec','resume','-m',registry['requested_model'],'--json','--skip-git-repo-check','-o',str(job/'response.txt'),registry['session_id'],'-']
start=datetime.now(timezone.utc)
with (job/'request.json').open('x',encoding='utf-8') as stream:json.dump({'attempt_id':job.name,'round_id':relative.parts[0],'session_id':registry['session_id'],'requested_model':registry['requested_model'],'argv':argv,'authored_prompt_sha256':hashlib.sha256(authored.encode('utf-8')).hexdigest(),'submitted_wrapper_sha256':hashlib.sha256(submitted).hexdigest(),'requested_image_calls':1,'start_utc':start.isoformat(),'backing_image_model':None,'inputs':inputs,'runner_sha256':hashlib.sha256(relocate(Path(__file__)).read_bytes()).hexdigest()},stream,indent=2)
try:
    with (job/'events.jsonl').open('xb') as out,(job/'stderr.log').open('xb') as err:result=subprocess.run(argv,input=submitted,stdout=out,stderr=err,cwd=project,creationflags=subprocess.CREATE_NO_WINDOW)
    outcome={'exit_code':result.returncode}
except OSError as error:outcome={'exit_code':None,'error_type':type(error).__name__,'error':str(error)}
end=datetime.now(timezone.utc);outcome.update({'end_utc':end.isoformat(),'elapsed_seconds':(end-start).total_seconds(),'raw_exists':(job/'raw.png').is_file()})
with (job/'execution.json').open('x',encoding='utf-8') as stream:json.dump(outcome,stream,indent=2)
print(json.dumps(outcome))
