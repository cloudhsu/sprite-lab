"""Inventory the audit checkpoint and close only our isolated QA browser."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import hashlib,json,urllib.request
root=relocate(Path(__file__)).resolve().parents[1];r6=relocate(root/'evidence/experiments/R006')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[root/'METHOD.md',root/'review-readiness.json',root/'viewer/catalog.json',root/'viewer/app.js',
       root/'viewer/index.html',root/'viewer/workflow-build.json',root/'viewer/workflow-content.html',
       root/'viewer/workflows.html',root/'runtime/generation-hold.json',root/'tools/invoke_luna.py',
       r6/'outcome.json',r6/'STATISTICS.md',r6/'statistics.json',r6/'ASSESSMENT.md',r6/'REVIEW_RECOVERY.md',
       r6/'reviews/ASTRA-review-process-audit.md',r6/'reviews/owner-review.json',
       r6/'checks/review-readiness-A01.json',r6/'checks/browser-review-A01.json',r6/'checks/browser-review-A02.json',
       r6/'checks/technical-A02/report.json']
# Working-file cutoff hashes, not a promise that future document revisions may not change.
value={'checkpoint_id':'REVIEW-AUDIT-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),
       'scope':'Current audit/document/browser checkpoint; prior raw generation and layer artifacts remain in round attempts/composites with their own hashes.',
       'document_revision_policy':'Changes after this cutoff require a new record/version; this manifest is retained unchanged.',
       'browser_qa':'PASS after same-document navigation correction; failed A01 retained',
       'art_acceptance':'NONE; six related artifacts blocked; no anatomy fix claimed',
       'files':[{'path':lab_relative(p, root).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]}
folder=r6/'checkpoints/REVIEW-AUDIT-C001';folder.mkdir(parents=True,exist_ok=False)
with (folder/'inventory.json').open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
with (folder/'README.md').open('x',encoding='utf-8') as f:
 f.write('# 審查失效稽核檢查點\n\n這是當下工作文件與網頁的hash切面，並非美術通過或新手模完成。原始失敗、原AI判讀、使用者更正、呼叫前hold、統計與13份來源MD/8張流程圖可追溯。\n\n瀏覽器驗證A02通過40張檢視圖、54個本機來源連結、13個MD來源、桌機/手機排版及既有3D/第二版透視檢視；A01導航失敗原稿保留。候選門檻0通過、6阻擋。\n\n[inventory.json](inventory.json)保留完整檔案SHA；未來修訂另建紀錄。\n')
print(json.dumps({'checkpoint':str(folder),'files':len(paths),'QA':'PASS','art_accepted':False}))
