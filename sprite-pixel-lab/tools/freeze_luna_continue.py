"""Freeze R013 three remaining direct skill calls and reused R012 control."""
from pathlib import Path
import json
import luna_reference_continue as g

for job_id in g.JOBS:
    job=g.BASE/'attempts'/job_id;literal=json.dumps(g.read(job/'tool-packet.json'),ensure_ascii=False)
    script='// @exec: {"yield_time_ms": 120000, "max_output_tokens": 700}\nconst packet = '+literal+';\nconst startedAt = new Date().toISOString(), startedMs = Date.now();\nconst result = await tools.image_gen__imagegen(packet);\ntext({job_id: '+json.dumps(job_id)+', image_calls: 1, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, output_hint: result.output_hint, route: "original Luna / imagegen skill / built-in", backing_image_model: "UNKNOWN"});\n'
    with (job/'direct-call.js').open('x',encoding='utf-8')as f:f.write(script)
files=sorted(p for p in g.BASE.rglob('*')if p.is_file())+[Path(g.__file__),Path(__file__),g.APP/'tools/luna_skill_collect.py',Path(g.transcript.__file__),g.APP/'tools/collect_reference_artifact.py',g.APP/'tools/finish_b_repeat.py',g.APP/'research/experiments/R005/B/P1/palette.json',g.APP/'research/experiments/R012/attempts/PIXEL-R012-ORIGINAL-A01/raw.png',g.APP/'research/experiments/R012/attempts/PIXEL-R012-ORIGINAL-A01/gui-result.json']
g.put(g.BASE/'candidate-v2.json',{'status':'AWAITING_ORIGINAL_ASTRA','previous_candidate_sha256':g.sha(g.BASE/'candidate.json'),'jobs':g.JOBS,'execution_forms':['literal frozen direct-call.js as exec input','same frozen file cmd-read and executed through AsyncFunction; source read must match and host image evidence must match'], 'bound_files':[{'path':p.relative_to(g.ROOT).as_posix(),'sha256':g.sha(p)}for p in files]})
print(g.sha(g.BASE/'candidate-v2.json'))
