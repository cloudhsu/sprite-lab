"""One recorded, task-scoped CLI capability invocation. No image generation."""
from pathlib import Path
import subprocess
import json
import hashlib
from datetime import datetime, timezone

job = Path(__file__).resolve().parent
project = job.parents[4]
exe = Path(r'C:\Users\cloud_hsu\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe')
argv = [str(exe), 'exec', '-m', 'gpt-6-luna', '--json', '-s', 'workspace-write', '-C', str(project), '--skip-git-repo-check', '-o', str(job / 'response.txt'), '-']
prompt = (job / 'prompt.txt').read_bytes()
start = datetime.now(timezone.utc).isoformat()
with (job / 'request.json').open('x', encoding='utf-8') as stream:
    json.dump({'purpose':'CAPABILITY_ONLY_NO_GENERATION','argv':argv,'requested_model':'gpt-6-luna','prompt_sha256':hashlib.sha256(prompt).hexdigest(),'start_utc':start,'observed_image_calls':0}, stream, indent=2)
try:
    with (job / 'events.jsonl').open('xb') as stdout, (job / 'stderr.log').open('xb') as stderr:
        result = subprocess.run(argv, input=prompt, stdout=stdout, stderr=stderr, creationflags=subprocess.CREATE_NO_WINDOW)
    outcome = {'exit_code':result.returncode,'end_utc':datetime.now(timezone.utc).isoformat()}
except OSError as error:
    outcome = {'exit_code':None,'error_type':type(error).__name__,'error':str(error),'end_utc':datetime.now(timezone.utc).isoformat()}
with (job / 'execution.json').open('x', encoding='utf-8') as stream:
    json.dump(outcome, stream, indent=2)
print(json.dumps(outcome))
