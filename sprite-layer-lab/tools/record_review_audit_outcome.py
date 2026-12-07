"""Close this audit checkpoint honestly; no claim that the artwork is fixed."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import hashlib,json
root=relocate(Path(__file__)).resolve().parents[1];r5=relocate(root/'evidence/experiments/R005');r6=relocate(root/'evidence/experiments/R006')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.now(timezone.utc).isoformat()
qc=json.loads((r6/'checks/technical-A02/report.json').read_text(encoding='utf-8'))
assert len(qc['calls'])==9 and all(c['raw_returned'] and c['exact_call_source_hash_matches'] for c in qc['calls'])
held=r6/'attempts/R006-A-NW-F05-BODY-A02/control-hold.json'
assert not (held.parent/'request.json').exists() and not (held.parent/'execution.json').exists() and not (held.parent/'raw.png').exists()
hold=json.loads(held.read_text(encoding='utf-8'));assert hold['call_attempted'] is False
outcome={'recorded_at_utc':now,'status':'INITIAL_ART_OWNER_REJECTED_REPAIRS_STOPPED',
 'initial':{'returned_calls':{'A':4,'B':2},'owner_rejected_final_frames':{'A':2,'B':2},'primary_accepted_frames':{'A':0,'B':0}},
 'completed_repair_calls':{'A':1,'B':2},'total_returned_calls':{'A':5,'B':4},
 'unreviewed_repair_raws':['R006-B-NW-F03-FULL-A02','R006-B-NW-F05-FULL-A02'],
 'held_before_call':'R006-A-NW-F05-BODY-A02','held_call_counted_as_generation_failure':False,
 'exact_call_source_hash_matches':True,'all_returned_submitted_prompts_match_authored':all(c['submitted_prompt_matches_authored'] for c in qc['calls']),
 'final_review_candidates':0,'underlying_image_model':None,'image_model_reason':'not exposed by built-in tool',
 'Astra_audit':'reviews/ASTRA-review-process-audit.md','recovery_contract':'REVIEW_RECOVERY.md',
 'new_articulated_hand_guide_implemented':False,'comparison_conclusion':'No accepted hand results in either method; efficacy winner unsupported.',
 'next_step':'Validate one full F05 left-arm/palm orientation chain with credible matched-pose evidence before new generation.',
 'skill_files_modified':False}
with (r6/'outcome.json').open('x',encoding='utf-8') as f:json.dump(outcome,f,ensure_ascii=False,indent=2);f.write('\n')
with (r6/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
 f.write(json.dumps({'timestamp_utc':now,'step':'S05','status':'HELD_BEFORE_TOOL_CALL','job':held.parent.name,'call_attempted':False,
                    'control_record':lab_relative(held, r6).as_posix(),'queue_wrapper_exit':'Old runner exited after missing execution; this was a deliberate pre-call hold,not a tool failure.'},ensure_ascii=False)+'\n')
 f.write(json.dumps({'timestamp_utc':now,'step':'S08','status':'REVIEW_PROCESS_AUDITED','ready_candidates':0,'all_art_fixed':False},ensure_ascii=False)+'\n')
for p,notice in [(r5/'00_README.md','目前處置：V003/F05與V004/F05皆遭使用者否決。原始判讀與更正並存；正式人物候選0。'),
                 (r6/'00_README.md','目前處置：初輪A/B各2格的空手遭使用者群組否決；9次已回圖，下一個呼叫前受控停止。正式人物候選0。'),
                 (r6/'WORKFLOW.md','目前處置：保留初輪與3張已回修正raw，下一個呼叫在工具前hold。以下為原設計流程，並非已全部通過。')]:
 text=p.read_text(encoding='utf-8');history=p.parent/'history/entry';history.mkdir(parents=True,exist_ok=True)
 snap=history/(p.stem+'-'+sha(p)+'.md')
 if not snap.exists():snap.write_bytes(p.read_bytes())
 lines=text.splitlines();lines[1:1]=['','**'+notice+'**','', '[Astra失效稽核](reviews/ASTRA-review-process-audit.md) · [恢復門檻](REVIEW_RECOVERY.md)' if p.parent==r6 else '[最新否決](reviews/OWNER-V004-WRIST-002.md)']
 p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
with (root/'evolution.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-024','recorded_at_utc':now,
 'type':'ASTRA_AUDIT_AND_REQUIRED_EVIDENCE_BLOCK','method_version':'0.13','all_six_flagged_artifacts_blocked':True,
 'new_generation_hold_verified':True,'new_hand_model_implemented':False,
 'authority':'User corrections preserved over past AI support; raw/history retained.'},ensure_ascii=False)+'\n')
print(json.dumps({'returned_calls':9,'held_no_call':1,'ready_candidates':0,'art_fixed':False}))
