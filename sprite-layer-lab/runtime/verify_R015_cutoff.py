from pathlib import Path
import hashlib,json,re
from urllib.parse import unquote,urlsplit
p=Path(__file__).resolve().parents[1];r=p/'evidence/experiments/R015';cut=r/'checkpoints/C001';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();data=json.loads((cut/'inventory.json').read_text());count=0
for item in data['files']:assert sha(r/item['path'])==item['sha256'];count+=1
for item in data['authority_and_view_snapshots']:assert sha(cut/item['snapshot'])==item['sha256'];count+=1
checked=0;broken=[]
files=list(p.glob('*.md'))+[r/name for name in ['00_README.md','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md']]
for file in files:
 for target in re.findall(r'\]\(([^)]+)\)',file.read_text(encoding='utf-8')):
  target=target.strip('<>');u=urlsplit(target)
  if u.scheme or target.startswith('#') or not target:continue
  path=(file.parent/unquote(u.path)).resolve();checked+=1
  if not path.exists():broken.append({'source':str(file),'target':target})
assert not broken,broken;hold=json.loads((p/'runtime/generation-hold.json').read_text());assert not any(name.startswith('R015-') for name in hold['allowed_trial_jobs']);browser=json.loads((r/'checks/browser-all-A02/report.json').read_text());assert browser['status']=='PASS';result={'status':'PASS_SOURCE_CUTOFF_AND_ACTIVE_LINKS_NOT_ART_ACCEPTANCE','frozen_hashes_read_back':count,'active_markdown_links_checked':checked,'broken':broken,'calls':18,'new_frames':56,'all_frames':64,'all_R015_call_allowances_closed':True,'owner_acceptance':'NOT_REVIEWED'};(p/'runtime/R015-final-readback.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
