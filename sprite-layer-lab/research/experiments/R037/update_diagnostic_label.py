"""Label existing diagnostic composites accurately; retain pre-label catalog."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def main():
    p=APP/'viewer/catalog.json';before=p.read_bytes();data=json.loads(before)
    with (BASE/'checks/catalog-before-diagnostic-label.json').open('xb') as stream:stream.write(before)
    for v in data['versions']:
        if v['id'].startswith('R037-'):
            f=v['directions']['SE']['frames'][0];f['diagnostic_only']=True
            for name in ['complete-arm1024.png','complete-weapon1024.png','candidate-contact96.png']:
                f['sources'].append({'label':'完整父來源／'+name if name!='candidate-contact96.png' else '候選局部窗／96','path':'../evidence/experiments/R037/inputs/'+name})
    p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())


if __name__=='__main__':main()
