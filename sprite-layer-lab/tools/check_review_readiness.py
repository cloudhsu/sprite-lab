"""A required-evidence gate, not an automatic anatomical correctness detector.

An UNKNOWN/REVIEW or owner-rejected image cannot become a review candidate.
Evidence presence alone does not certify that a pose is humanly reachable.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse,hashlib,json
root=relocate(Path(__file__)).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
required=['both_visible_hand_sides','palm_surface_thumb_and_finger_order',
          'whole_arm_rotation_reachability','source_lengths_and_occlusion',
          'final_visible_geometry_and_edges']
parser=argparse.ArgumentParser()
parser.add_argument('--manifest',required=True);parser.add_argument('--out',required=True)
args=parser.parse_args();manifest=relocate(Path(args.manifest));data=json.loads(manifest.read_text(encoding='utf-8'))
rows=[]
for case in data['cases']:
    reasons=[];image=relocate(root/case['image']).resolve();lab_relative(image, root)
    if not image.exists() or sha(image)!=case['image_sha256']:reasons.append('IMAGE_HASH_MISMATCH')
    if case.get('owner_disposition')=='REJECTED':reasons.append('OWNER_REJECTED_ARTIFACT')
    for name in required:
        check=case.get('checks',{}).get(name,{})
        if check.get('status')!='PASS':reasons.append(name+':'+check.get('status','MISSING'));continue
        if not check.get('evidence'):reasons.append(name+':EVIDENCE_MISSING');continue
        for proof in check['evidence']:
            path=relocate(root/proof['path']).resolve();lab_relative(path, root)
            if not path.is_file() or sha(path)!=proof['sha256']:reasons.append(name+':EVIDENCE_HASH_MISMATCH')
        if name=='whole_arm_rotation_reachability' and check.get('basis') not in ['validated_articulated_model_multi_view','matched_full_arm_pose_reference']:
            reasons.append(name+':NO_MATCHED_REACHABILITY_BASIS')
    rows.append({'case_id':case['case_id'],'image_sha256':case['image_sha256'],
                 'review_ready':not reasons,'blockers':reasons})
report={'manifest_sha256':sha(manifest),'status':'PASS' if all(r['review_ready'] for r in rows) else 'BLOCKED',
        'ready_count':sum(r['review_ready'] for r in rows),'blocked_count':sum(not r['review_ready'] for r in rows),
        'cases':rows,'scope':'Required evidence/disposition check only; no claim of automatic anatomy detection or certified human joint ranges.'}
out=relocate(Path(args.out));out.parent.mkdir(parents=True,exist_ok=True)
with out.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:report[k] for k in ['status','ready_count','blocked_count']}))
raise SystemExit(0 if report['status']=='PASS' else 1)
