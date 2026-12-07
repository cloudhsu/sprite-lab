"""Expose preserved 3D color/line sources separately from rendered edit targets."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import hashlib
import json
import re

APP=relocate(Path(__file__)).resolve().parents[1]
MASTER=relocate(APP/'evidence/production/MOTION-002-20261203/guides')


def reference_fields(action,direction,source):
    base=MASTER/action/direction/f'F{source+1:02}'
    result={}
    for key,name in [('motion_guide','volume.png'),('line_guide','lineart.png')]:
        p=base/name
        if p.is_file():
            result[key]='../'+lab_relative(p, APP).as_posix()
            result[key+'_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def refresh():
    p=APP/'viewer/catalog.json';data=json.loads(p.read_text(encoding='utf-8'));count=0
    for version in data['sequences']:
        action=version.get('action','atk01')
        for direction,clip in version['directions'].items():
            for index,frame in enumerate(clip['frames']):
                match=re.match(r'(atk01|atk02|atk03)/F(\d+)',frame.get('label',''))
                frame_action=match[1]if match else action
                native=re.fullmatch(r'F(\d+)',frame.get('native_source',''))
                source=int(match[2])-1 if match else int(native[1])-1 if native else (1 if action=='idle'and index==3 else index)
                fields=reference_fields(frame_action,direction,source)
                frame.update(fields);count+=bool(fields)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'frames_with_separate_color_and_line_sources':count,'raw_edits':0}))


if __name__=='__main__':refresh()
