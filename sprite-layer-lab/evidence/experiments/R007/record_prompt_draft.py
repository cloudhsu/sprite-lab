"""Record the literal prompt draft and separate it from unrun image tests."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=root/'reviews/ASTRA-prompt-review.md'
assert review.is_file(),'Astra review required before recording this prompt pack'
now=datetime.now(timezone.utc).isoformat()
for name in ['workflow-content.html','workflows.html','workflow-build.json']:
 p=project/'viewer'/name;dest=root/'history/viewer'/(p.stem+'-'+sha(p)+p.suffix)
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(p.read_bytes())
files=[root/'prompts/F05-BODY-left-hand-v3.txt',root/'PROMPT_CHANGES.md',root/'INPUT_READINESS.md',root/'WORKFLOW.md',review]
record={'id':'R007-PROMPT-v3-DRAFT','created_at_utc':now,'status':'PROMPT_REVIEW_ONLY',
 'method_version':'0.13','image_calls':0,'image_quality_successes':None,'image_quality_failures':None,
 'quality_results_status':'NOT_TESTED','luna_session_replaced':False,
 'generation_hold_active':json.loads((project/'runtime/generation-hold.json').read_text(encoding='utf-8'))['active'],
 'articulated_hand_guide_ready':False,'source_pose_reachability_verified':False,
 'files':[{'path':p.relative_to(project).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],
 'attribution':'Prompt clarity is reviewed. No image quality improvement or prompt-only causal effect is claimed.'}
with (root/'prompt-draft-record.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
with (project/'evolution.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-025','recorded_at_utc':now,
 'type':'ANATOMY_PROMPT_V3_DRAFT_REVIEW','round':'R007','image_calls':0,'guide_not_ready':True,
 'prompt':'evidence/experiments/R007/prompts/F05-BODY-left-hand-v3.txt',
 'previous_audit_HTML_retained_in':'evidence/experiments/R007/history/viewer','skill_files_modified':False},ensure_ascii=False)+'\n')
print(json.dumps({'prompt_draft':'v3','image_calls':0,'generation_hold':record['generation_hold_active']}))
