"""Expose input guide and non-return evidence; do not invent a model frame."""
from pathlib import Path
import copy,json
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def main():
    assert read(BASE/'outcome.json')['returned_images']==0
    p=APP/'viewer/catalog.json';before=p.read_bytes();cat=json.loads(before);assert not any(v['id'].startswith('R043-') for v in cat['versions'])
    with (BASE/'checks/catalog-before-R043.json').open('xb') as f:f.write(before)
    original=next(v for v in cat['versions'] if v['id']=='R016-V002');frame=copy.deepcopy(next(f for f in original['directions']['SE']['frames'] if f['id']=='F02'));frame.update(image='../evidence/experiments/R043/inputs/04-F02-blade-geometry-native1254.png',source_only=True,diagnostic_only=True,primary_label='輸入單刃導引／本輪未回圖',phase='參照4輸入準備；模型觀測缺失',verdict='NO_RETURN_SOURCE_QUALITY_UNOBSERVED',note='唯一請求被服務input moderation400擋下；guide不是模型回圖或最終人物，品質與參照效果無觀測。',layers=[{'id':'GUIDE-INPUT-ONLY','label':'單刃導引／只作輸入','image':'../evidence/experiments/R043/inputs/04-F02-blade-geometry-native1254.png','sha256':read(BASE/'checks/guide-support.json')['guide_sha256']}],diagnostics=[{'id':'R043-'+k,'label':label,'image':'../evidence/experiments/R043/'+name} for k,label,name in [('overlay','導引疊回原護手／非模型成品','previews/GUIDE-over-original-guard1254.png'),('base','完整刃根終止邊／5倍診斷','previews/guide-over-guard-same-window5x.png'),('control','R042歷史來源／不同回合且已退回','inputs/CONTROL-R042-raw1254.png')]],sources=[{'label':n,'path':'../evidence/experiments/R043/'+n} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/guide-calibration-v1.json','contracts/hold-close-receipt.json','attempts/R043-SE-F02-VISIBLE-BLADE-A01/prompt.txt','attempts/R043-SE-F02-VISIBLE-BLADE-A01/selected-no-image-execution.json','publication-brief-deferred.json']]);frame.pop('composition_record',None)
    cat['versions'].append({'id':'R043-GUIDE','label':'R043 · 輸入導引已備／服務未回圖','artifact_kind':'GEOMETRY_GUIDE','status':'INPUT_MODERATION_NO_RETURN','owner_acceptance':'NOT_REVIEWED','record':'../evidence/experiments/R043/WORKFLOW.md','models':{'orchestrator':'ExistingLunaobservedgpt-6-luna','tool':'image_gen__imagegen','image_model':None,'note':'本輪1請求0回圖，影像模型未回報。'},'directions':{'SE':{'status':'僅輸入guide／無模型來源','playback_allowed':False,'frames':[frame]}}})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R043_INPUT_GUIDE_AND_NO_RETURN_REGISTERED_NO_FAKE_RESULT')
if __name__=='__main__':main()
