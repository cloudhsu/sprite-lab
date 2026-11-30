"""Compute only independently observed, same-name guard/tip proxy residuals.

Observations are AI estimates with radii, not automatic pose extraction or truth.
"""
from pathlib import Path
import hashlib
import json
import math

BASE=Path(__file__).resolve().parent


def main():
    observed={'A':{'guard':([840,706],4),'tip':([1047,721],2)},
              'B':{'guard':([838,720],4),'tip':([1027,731],2)}}
    target=json.loads((BASE/'inputs/projected-joints.json').read_text(encoding='utf-8'))['projected_joints']
    rows=[]
    for arm,points in observed.items():
        for name,(xy,radius) in points.items():
            expected=[v*1254/512 for v in target[name]]
            distance=math.dist(xy,expected)
            low,high=max(0,distance-radius),distance+radius
            state='ABOVE_THRESHOLD_WARNING' if low>24 else 'WITHIN_DIAGNOSTIC_TOLERANCE' if high<=24 else 'UNKNOWN_THRESHOLD_CROSSED'
            rows.append({'arm':arm,'proxy':name,'observed_xy':xy,'observation_radius_px':radius,'target_xy':expected,
                         'distance_px':distance,'distance_interval_px':[low,high],'threshold_px':24,'classification':state})
    result={'scope':'Same-name projected proxies only; no mutation, bone-length inference or art acceptance',
            'observation_source':'reviews/astra-results.md','observation_source_sha256':hashlib.sha256((BASE/'reviews/astra-results.md').read_bytes()).hexdigest(),
            'rows':rows,'excluded':{'head':'Hair silhouette centre is not directly comparable to internal head joint',
                                   'grip':'UNKNOWN: do not replace by visible fist or cuff centre','ankles':'UNKNOWN: internal ankle joints not observed',
                                   'sword_axis':'UNKNOWN: no >=20px independent handle axis in either image'},'image_calls':0}
    output=BASE/'analysis/A01/proxy-residuals.json'
    with output.open('x',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
    print(json.dumps({'measured_same_name_pairs':len(rows),'warning_images':len({r['arm'] for r in rows if r['classification']=='ABOVE_THRESHOLD_WARNING'}),'results':rows}))


if __name__=='__main__':
    main()
