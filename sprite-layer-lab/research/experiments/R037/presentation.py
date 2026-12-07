"""Register two diagnostic full-body composites in the existing viewer."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:'../'+p.relative_to(APP).as_posix()


def main():
    path=APP/'viewer/catalog.json';before=path.read_bytes();catalog=json.loads(before)
    assert not any(v['id'].startswith('R037-') for v in catalog['versions'])
    for group in ['CONTROL','CANDIDATE']:
        recipe=read(BASE/'composites'/(group+'.json'));parts=recipe['layers']
        frame={'id':'F03','duration_ms':140,'phase':'SE舉劍過頭／單格全身診斷','image':rel(BASE/'composites'/(group+'.png')),
            'primary_label':'全身對照診斷／非正式成果','verdict':'DIAGNOSTIC_VISUAL_REVIEW_PENDING','source_only':False,'diagnostic_only':True,
            'note':'CONTROL共用原握持／CANDIDATE只換B窗；新部件比例與正式接受仍未知。',
            'composition_record':rel(BASE/'composites'/(group+'.json')),
            'layers':[{'id':p['id'],'label':p['id']+'／診斷來源，非採用','image':'../'+p['source'],'sha256':p['sha256']} for p in parts],
            'diagnostics':[{'id':'R037-'+key,'label':label,'image':rel(BASE/'previews'/name)} for key,label,name in [
                ('pair','同512畫布全身對照／固定地面線','fullbody-pair-light.png'),('dark','全身深底對照','fullbody-pair-navy.png'),
                ('teal','全身青底對照','fullbody-pair-teal.png'),('shoulder','固定肩臂裁窗，2×','shoulder-pair-fixed-crop.png'),
                ('grip','固定握持裁窗，2×','grip-pair-fixed-crop.png')]],
            'sources':[{'label':name,'path':rel(BASE/name)} for name in ['contracts/trial-v1.json','checks/input-coordinate-proof.json','checks/composition.json','WORKFLOW.md','STATISTICS.md','inputs/complete-arm1024.png','inputs/complete-weapon1024.png','inputs/candidate-contact96.png']]}
        catalog['versions'].append({'id':'R037-'+group,'label':'R037 · '+group+'單格全身診斷／非正式成果','artifact_kind':'DIAGNOSTIC_FULLBODY_COMPOSITE',
            'status':'DIAGNOSTIC_VISUAL_REVIEW_PENDING','review_ready':False,'owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),
            'models':{'orchestrator':'root deterministic composition;existing Luna parents','image_model':None,'note':'本輪0call；原始生成底層影像模型UNKNOWN。'},
            'directions':{'SE':{'status':'SINGLE_FRAME_DIAGNOSTIC','playback_allowed':False,'frames':[frame]}}})
    with (BASE/'checks/catalog-before-R037.json').open('xb') as stream:stream.write(before)
    path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    print('R037_TWO_SINGLE_FRAME_FULLBODY_DIAGNOSTICS_REGISTERED')


if __name__=='__main__':main()
