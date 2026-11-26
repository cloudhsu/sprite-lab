"""R001-only recorded invocation of the existing Luna role. Not a shared runner.

Gap: the installed art tools provide mechanical QC and documented CLI commands,
but no project attempt wrapper. This wrapper only records one CLI resume call;
it never writes prompts, selects art, composes layers or accepts an image.
"""
from pathlib import Path
import sys, json, subprocess, hashlib
from datetime import datetime, timezone

round_dir = Path(__file__).resolve().parent
project = round_dir.parents[2]
job = Path(sys.argv[1]).resolve()
if not job.is_relative_to(round_dir / 'attempts') or not job.is_dir():
    raise SystemExit('Expected an existing R001 attempt directory')
registry = json.loads((project / 'actors.json').read_text(encoding='utf-8'))
luna = registry['luna']
exe = Path(r'C:\Users\cloud_hsu\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe')
authored = (job / 'prompt.txt').read_text(encoding='utf-8')
inputs = json.loads((job / 'inputs.json').read_text(encoding='utf-8')) if (job / 'inputs.json').is_file() else None
wrapper = '''Continue your existing raw-image executor role. Generate exactly ONE raw image with the actual built-in image-generation tool, using the authored prompt below verbatim. No extra variants, no cleanup, no composition, no other agents, no external paid services, no configuration/Git changes. Inspect any explicitly provided reference paths before generation. Request true transparency. Save or byte-copy only the raw result of this exact tool call to RAW_DESTINATION. Preserve its actual dimensions and alpha. Use the tool-returned artifact path or an unambiguous exact-call mapping; never pick a global latest PNG. If you cannot bind an output to this call, report UNKNOWN and stop, without another generation. Return JSON with actual submitted prompt, tool/call identity when exposed, raw source and destination, dimensions, requested/returned orchestration model, exposed backing image model or null, and limits. Do not print image base64.\n\nRAW_DESTINATION: DESTINATION_VALUE\n\nAUTHORED PROMPT (VERBATIM):\n'''
wrapper = wrapper.replace('DESTINATION_VALUE', str(job / 'raw.png'))
submitted = (wrapper + authored).encode('utf-8')
with (job / 'submitted-wrapper.txt').open('xb') as stream:
    stream.write(submitted)
argv = [str(exe),'exec','resume','-m',luna['requested_model'],'--json','--skip-git-repo-check','-o',str(job/'response.txt'),luna['session_id'],'-']
start = datetime.now(timezone.utc)
with (job / 'request.json').open('x', encoding='utf-8') as stream:
    json.dump({'attempt_id':job.name,'session_id':luna['session_id'],'requested_model':luna['requested_model'],'argv':argv,'authored_prompt_sha256':hashlib.sha256(authored.encode('utf-8')).hexdigest(),'submitted_wrapper_sha256':hashlib.sha256(submitted).hexdigest(),'requested_image_calls':1,'start_utc':start.isoformat(),'backing_image_model':None,'inputs':inputs},stream,indent=2)
try:
    with (job/'events.jsonl').open('xb') as stdout, (job/'stderr.log').open('xb') as stderr:
        result = subprocess.run(argv,input=submitted,stdout=stdout,stderr=stderr,cwd=project,creationflags=subprocess.CREATE_NO_WINDOW)
    outcome={'exit_code':result.returncode}
except OSError as error:
    outcome={'exit_code':None,'error_type':type(error).__name__,'error':str(error)}
end=datetime.now(timezone.utc)
outcome.update({'end_utc':end.isoformat(),'elapsed_seconds':(end-start).total_seconds(),'raw_exists':(job/'raw.png').is_file()})
with (job/'execution.json').open('x',encoding='utf-8') as stream:
    json.dump(outcome,stream,indent=2)
print(json.dumps(outcome))
