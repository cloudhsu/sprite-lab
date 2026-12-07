"""Register real material result and exact common-neighbor clips in one viewer."""
from pathlib import Path
import copy,hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:'../'+p.relative_to(APP).as_posix()


def main():
    assert read(BASE/'checks/application.json')['outside_mask_RGBA_changed_pixels']==0
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before)
    assert not any(v['id'].startswith('R039-') for v in catalog['versions'])
    original=next(v for v in catalog['versions'] if v['id']=='R016-V002');(BASE/'sequences').mkdir()
    for group in ['CONTROL','CANDIDATE']:
        imagepaths=[BASE/'inputs/F02-original1254.png' if group=='CONTROL' else BASE/'composites/F02-CANDIDATE.png',BASE/'inputs/F03-B-style-context1254.png',BASE/'inputs/F04-common1254.png']
        recipepaths=[BASE/'inputs/F02-original-recipe.snapshot.json' if group=='CONTROL' else BASE/'composites/F02-CANDIDATE.json',BASE.parent/'R038/inputs/F03-CANDIDATE.json',BASE.parent/'R038/inputs/F04-common.json']
        frames=[];exposures=[]
        for index,(frameid,duration,image,recipepath) in enumerate(zip(['F02','F03','F04'],[90,140,65],imagepaths,recipepaths)):
            frame=copy.deepcopy(next(f for f in original['directions']['SE']['frames'] if f['id']==frameid));recipe=read(recipepath)
            frame.update(image=rel(image),duration_ms=duration,composition_record=rel(recipepath),diagnostic_only=True,source_only=False,
                primary_label='刀身材質三格診斷／非正式成果',verdict='MATERIAL_REVIEW_PENDING',
                phase=['抬肘／刀身內材質對照','舉劍過頭／共用B握持格','前踏啟斬／共用原格'][index],
                note='只改F02預定1988內區RGB；原alpha／外部RGBA不變，原圖區外變動另記。材質與1倍速感受仍待審。',
                layers=[{'id':part['id'],'label':part['id']+'／實際診斷圖層','image':'../'+part['source'],'sha256':part['sha256']} for part in recipe['layers']],
                diagnostics=[{'id':'R039-'+key,'label':label,'image':rel(BASE/'previews'/name)} for key,label,name in [
                    ('material','同一刀身裁窗：原材質／候選','blade-material-fixed-crop.png'),('mask','事前內區／不是新外輪廓','source-interior-mask-reading.png'),
                    ('strip','三格有序對照／淺底','ordered-three-light.png'),('dark','三格有序對照／深底','ordered-three-navy.png'),('teal','三格有序對照／青底','ordered-three-teal.png')]],
                sources=[{'label':name,'path':rel(BASE/name)} for name in ['contracts/trial-v1.json','contracts/interpretation-v1.json','contracts/preflight-v1.json','checks/raw-source-report.json','checks/application.json',
                    'attempts/R039-SE-F02-BLADE-MATERIAL-A01/raw.png','layers/material-RGB-viewing-plane1254.png','inputs/interior-mask1254.png','previews/'+group+'-three-once.apng','WORKFLOW.md','STATISTICS.md']])
            frames.append(frame);exposures.append({'id':frameid,'source':image.relative_to(APP).as_posix(),'sha256':sha(image),'duration_ms':duration})
        sequence={'id':'R039-'+group,'kind':'MATERIAL_THREE_EXPOSURE_DIAGNOSTIC','frames':exposures,'canvas':[1254,1254],'pivot':[627.,959.7679596858778],
            'playback_mode':'once','total_duration_ms':295,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED'}
        with (BASE/'sequences'/(group+'.json')).open('x',encoding='utf-8') as stream:json.dump(sequence,stream,ensure_ascii=False,indent=2);stream.write('\n')
        catalog['versions'].append({'id':'R039-'+group,'label':'R039 · '+group+'刀身內材質／三格診斷','artifact_kind':'DIAGNOSTIC_TEMPORAL_SEQUENCE',
            'status':'MATERIAL_REVIEW_PENDING','review_ready':False,'owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),
            'models':{'orchestrator':'Existing Luna observed gpt-6-luna','tool':'image_gen__imagegen','image_model':None,'note':'本輪1call，底層模型未公開；只抽取固定內區RGB，非原圖全圖服從。'},
            'directions':{'SE':{'status':'刀身材質診斷待審／非正式成果','playback_mode':'once','playback_allowed':True,'sequence_label':'三格單次295ms／只改首格內材質',
                'note':'同F03-B與F04，僅F02刀身內RGB不同；末格停住，重播回跳不當自然動作。','frames':frames}}})
    with (BASE/'checks/catalog-before-R039.json').open('xb') as stream:stream.write(before)
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    code=(BASE.parent/'R038/verify_playback.mjs').read_text('utf-8').replace('R038','R039').replace('prior_catalog_versions_identical:97','prior_catalog_versions_identical:99')
    with (BASE/'verify_playback.mjs').open('x',encoding='utf-8') as stream:stream.write(code)
    print('R039_TWO_ACTUAL_MATERIAL_DIAGNOSTIC_SEQUENCES_REGISTERED')


if __name__=='__main__':main()
