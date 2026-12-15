"""Append reviewed loader v2 wrappers/candidate; keep R009 v1 inputs intact."""
from pathlib import Path
import b_repeat_file_trial as g

for job_id in g.JOBS:
    job = g.BASE/'attempts'/job_id
    g.textfile(job/'function-call-v2.js',g.packet_loader(job_id,g.sha(job/'tool-packet.json')))
files = sorted(p for p in g.BASE.rglob('*') if p.is_file()) + [Path(g.__file__),Path(__file__),g.ROOT/'sprite-pixel-lab/tests/test_b_repeat_file_guard.py',Path(g.old.__file__),g.ROOT/'sprite-pixel-lab/tools/collect_reference_artifact.py']
g.put(g.BASE/'candidate-v2.json',{'status':'AWAITING_ORIGINAL_ASTRA','previous_candidate_sha256':g.sha(g.BASE/'candidate.json'),'jobs':g.JOBS,'changes':['hash and JSON decode from identical bytes','atomic one-use image-input ticket','JS validates exact job/packet hash/structure before image call','loader packet command uses normal write permissions'], 'bound_files':[{'path':p.relative_to(g.ROOT).as_posix(),'sha256':g.sha(p)} for p in files]})
print(g.sha(g.BASE/'candidate-v2.json'))
