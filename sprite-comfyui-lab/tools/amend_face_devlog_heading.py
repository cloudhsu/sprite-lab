"""Fix new root-authored U002 format; preserve pre-normalization bytes."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab'
post=LAB/'research/publications/COMFYUI-SERIES/posts/U002';meta=json.loads((post/'post.json').read_bytes())
txt=LAB/meta['folder']/'發文內容.txt';before=txt.read_bytes();digest=hashlib.sha256(before).hexdigest()
receipt=json.loads((post/'build-receipt.json').read_bytes())
if not any(r['path']==txt.relative_to(ROOT).as_posix() and r['sha256']==digest for r in receipt['artifacts']):raise ValueError('Draft changed since root build; protect author edits')
marker='【2D 精靈圖研究｜ComfyUI 工作流實驗-2】\n\n2/3'
after=before.decode('utf-8').replace(marker,'【2D 精靈圖研究｜ComfyUI 工作流實驗-2】 · 1/3\n\n2/3',1).encode('utf-8')
if before==after:raise ValueError('Expected one format change')
history=post/'history/COPY-A01';history.mkdir(parents=True,exist_ok=False)
with (history/'發文內容.txt.snapshot').open('xb') as f:f.write(before)
txt.write_bytes(after)
with (post/'copy-amendment-A01.json').open('x',encoding='utf-8') as f:json.dump({'reason':'Series parser requires Muse main-post heading ending with · 1/3; missing suffix fixed on root new draft before author review.',
    'before_sha256':digest,'after_sha256':hashlib.sha256(after).hexdigest(),'body_change':False,'online_change':False},f,ensure_ascii=False,indent=2);f.write('\n')
print('New draft heading corrected; previous bytes retained')
