"""Preserve FP01 and create a bounded elbow-mask variant, without repainting."""
from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
baseline=root/'build_fixed_parts_trial.py'
code=baseline.read_text(encoding='utf-8')
old="parts={}\nfor name,mask_array in masks.items():"
new="""# FP02: retain native pixels around a small common elbow cap; trim sleeve
# corners beyond the joint instead of letting them rotate as rigid triangles.
# This changes masks only. Bone anchors, hand, blade, poses and scales stay fixed.
elbow_distance=np.linalg.norm(xy-native['E'],axis=-1)
elbow_cap=elbow_distance<=42
upper_axis=unit(native['E']-native['S'])
upper_plane=np.sum((xy-native['E'])*upper_axis,axis=-1)<=0
fore_plane=np.sum((xy-native['E'])*d_fore,axis=-1)>=0
masks['UPPER']=(upper_domain&upper_plane)|elbow_cap
masks['FOREARM']=(fore_domain&fore_wrist&fore_plane)|elbow_cap
parts={}
for name,mask_array in masks.items():"""
assert code.count(old)==1
code=code.replace(old,new).replace('R002-FP01','R002-FP02').replace('fixed-parts/FP01','fixed-parts/FP02').replace('R002-FIXED-PARTS-v1','R002-FIXED-PARTS-v2').replace('fixed-parts-v1.json','fixed-parts-v2.json').replace('fixed-parts-FP01-lengths.json','fixed-parts-FP02-lengths.json')
target=root/'build_fixed_parts_fp02.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(code)
with (root/'contracts/FP02-mask-change.json').open('x',encoding='utf-8') as f:
    json.dump({'baseline_path':baseline.name,'baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'renderer_path':target.name,'renderer_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'change':'Only elbow domain masks: source-native circular overlap cap radius 42px, trim upper and forearm at their own elbow planes. No painted fill, no change to hand, blade, rig anchors, scales or pose order.','reason':'Astra and root observed rigid triangular sleeve artifacts in FP01 F01/F06.','owner_acceptance':'PENDING'},f,indent=2)
print(target)
