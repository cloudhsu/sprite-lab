"""Resolve one observed screen overlap using conservative 3D volume distance."""
from pathlib import Path
import json
import numpy as np
root=Path(__file__).resolve().parent;base=root/'variants/V04'
frame=json.loads((base/'model/rig-v4.json').read_text(encoding='utf-8'))['frames'][5]
parts=json.loads((base/'model/F06-mesh.json').read_text(encoding='utf-8'))['parts']
a=np.asarray(frame['joints']['guard']);b=np.asarray(frame['joints']['tip']);delta=b-a
boot=next(x for x in parts if x['id']==43);v=np.asarray(boot['vertices']);lo=v.min(axis=0);hi=v.max(axis=0)
cuts=[0.,1.]
for i in range(3):
    if abs(delta[i])>1e-15:
        cuts.extend(float(t) for t in [(lo[i]-a[i])/delta[i],(hi[i]-a[i])/delta[i]] if 0<t<1)
cuts=sorted(set(cuts));candidates=cuts.copy()
for left,right in zip(cuts[:-1],cuts[1:]):
    p=a+delta*(left+right)/2;active=(p<lo)|(p>hi);bound=np.where(p<lo,lo,hi)
    if active.any():
        slope=delta[active];intercept=(a-bound)[active];den=float(np.dot(slope,slope))
        if den>0:candidates.append(float(np.clip(-np.dot(slope,intercept)/den,left,right)))
def distance(t):p=a+delta*t;return float(np.linalg.norm(p-np.clip(p,lo,hi)))
t=min(candidates,key=distance);dist=distance(t);blade_radius=float(np.hypot(.026,.006));clearance=dist-blade_radius
assert clearance>0
value={'scope':'F06 blade vs anatomical LEFT leading boot only; 2D overlap in SE is not itself a collision. Not a general whole-body collision solver.','method':'Exact piecewise quadratic segment-to-axis-aligned boot-box distance, minus conservative blade cross-section bounding radius. Boot mesh vertices form that axis-aligned box.','world_units':'scene units','nearest_blade_axis_parameter':t,'blade_axis_to_boot_box_distance':dist,'conservative_blade_radius':blade_radius,'conservative_clearance_lower_bound':clearance,'intersection_with_leading_boot':False,'frame':'F06','view_independent':True}
with (root/'checks/F06-blade-boot-clearance.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2)
print(json.dumps(value))
