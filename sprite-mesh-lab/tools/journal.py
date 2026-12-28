"""Step log of a run: one line per step, written when it happens (owner, 2026-12-28: write the diary step by step).
from journal import step;  step('R003', 'S01', aim=..., inputs=[paths], outputs=[paths], result=..., short_of=..., decision=..., next=...)
Paths are given from the repository root; their SHA-256 is taken at that moment. Nothing written here is ever changed later."""
import datetime
import hashlib
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parent


def receipt(paths):
    out = []
    for p in paths:
        p = Path(p)
        p = p if p.is_absolute() else ROOT / p
        if p.is_dir():
            files = sorted(q for q in p.rglob('*') if q.is_file())
            h = hashlib.sha256(''.join(f'{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.relative_to(p).as_posix()}\n' for q in files).encode()).hexdigest()
            out.append({'path': p.relative_to(ROOT).as_posix() + '/', 'files': len(files), 'sha256_of_the_list_of_hashes': h})
        else:
            out.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    return out


def step(run, name, aim, inputs=(), outputs=(), result='', short_of='', decision='', next='', execution='DONE', **more):
    path = LAB / 'research/experiments' / run / 'workflow-events.jsonl'
    seq = 1 + (len(path.read_text(encoding='utf-8').splitlines()) if path.exists() else 0)
    e = {'seq': seq, 'round_id': run, 'step': name, 'at_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'execution': execution, 'aim': aim,
         'inputs': receipt(inputs), 'outputs': receipt(outputs), 'result': result, 'short_of': short_of, 'decision': decision, 'next': next, 'image_model_calls': 0, **more}
    with open(path, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
    return seq
