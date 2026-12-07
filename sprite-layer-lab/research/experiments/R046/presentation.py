"""Expose R045 evidence and the staged R046 contrast in the existing viewer."""
import copy,json
from register import BASE,APP,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    path=APP/'viewer/catalog.json';cat=read(path);assert not any(v['id'].startswith(('R045-','R046-')) for v in cat['versions'])
    parent=next(v for v in cat['versions'] if v['id']=='R016-V002')
    save(BASE/'checks/catalog-before.json',{'path':'viewer/catalog.json','sha256':sha(path),'source_commit':'964187919195d9e9f4ddaa1c44f596d3d4623545','preserved_in_git':True})
    for key in ['SOURCE','A','B','C','D']:
        sourceonly=key in ['SOURCE','B','C'];vid='R045-SOURCE' if key=='SOURCE' else 'R046-'+key
        version={'id':vid,'label':{'SOURCE':'R045 · 雙銀弧來源消融／非修補','A':'R046 · A 原雙甲／三格基準','B':'R046 · B 單甲視覺基準／原層不搬','C':'R046 · C 原甲核心拆層／原位重播','D':'R046 · D 原甲核心在袖根前／三格候選'}[key],'artifact_kind':'SOURCE_ABLATION_DIAGNOSTIC' if sourceonly else 'DIAGNOSTIC_TEMPORAL_SEQUENCE','status':'SOURCE_DIAGNOSTIC_NOT_ART_ACCEPTANCE' if sourceonly else 'LOCAL_DECOMPOSITION_SUPPORTED_SEQUENCE_DESIGN_HELD','owner_acceptance':'NOT_REVIEWED','record':rel((BASE.parent/'R045/WORKFLOW.md') if key=='SOURCE' else BASE/'WORKFLOW.md'),'models':{'orchestrator':'root deterministic sourceprocessing; existing Luna parentart','image_model':None,'note':'本輪零產圖，無新模型回傳；底層原影像模型UNKNOWN。'},'directions':{}}
        rows=read(BASE/'sequences'/(key+'.json'))['frames'] if key in ['A','D'] else [{'id':'F03','source':(BASE.parent/'R045/composites/CONTROL.png').relative_to(APP).as_posix() if key=='SOURCE' else (BASE/'composites'/(key+'.png')).relative_to(APP).as_posix(),'duration_ms':140}]
        frames=[]
        for row in rows:
            f=copy.deepcopy(next(f for f in parent['directions']['NE']['frames'] if f['id']==row['id']))
            if row['id']=='F03':rp=BASE.parent/'R045/composites/CONTROL.json' if key=='SOURCE' else BASE/'composites'/(key+'.json')
            else:rp=(APP/'viewer'/f['composition_record']).resolve()
            recipe=read(rp)
            f.update(image='../'+row['source'],composition_record=rel(rp),duration_ms=row['duration_ms'],source_only=sourceonly,diagnostic_only=True,primary_label='來源消融／非修補候選' if key=='SOURCE' else ('拆層重播控制／未正式採用' if sourceonly else '透明2D診斷／非正式採用'),verdict='REVIEW_OWNER_NOT_REVIEWED',note='只看NE/F03已定位雙來源肩甲；原64格不改。C/D原來源RGBA未改，247交疊像素受順序影響，含一點alpha取整差。完整甲邊仍部分BODY；原NE前後格仍雙弧，中格單弧造成紋飾落差，序列替換暫緩；一倍速感知UNKNOWN。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'R045-ablation','label':'R045：關頂層及原層對照','image':rel(BASE.parent/'R045/diagnostics/control-omit-top-source6x.png')},{'id':'R045-six','label':'R045：六原層／同窗6倍','image':rel(BASE.parent/'R045/diagnostics/all-six-source-planes6x.png')},{'id':'R046-stages','label':'R046：來源、抽層、疊序分開比較','image':rel(BASE/'previews/four-stage-shoulder6x-teal.png')},{'id':'R046-mask','label':'R046：明確金屬核心／非完整甲邊','image':rel(BASE/'previews/registered-metal-core-mask6x.png')},{'id':'R046-sequence','label':'R046：相同NE鄰格／同窗三格','image':rel(BASE/'previews/ordered-shoulders-NE3x-teal.png')}],sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/trial-v1.json','checks/composition.json','checks/alpha-order-rounding.json']]+[{'label':'R045來源定位','path':rel(BASE.parent/'R045/WORKFLOW.md')}])
            if key=='SOURCE':f['diagnostics'].insert(0,{'id':'R045-omit','label':'只關頂層／不是修補後成品','image':rel(BASE.parent/'R045/composites/OMIT-TOP-DIAGNOSTIC.png')})
            frames.append(f)
        version['directions']['NE']={'status':'單格可留／跨格紋飾不一致暫緩替換','playback_allowed':not sourceonly,'playback_mode':'once','sequence_label':'NE三格90／140／65ms，非完整攻擊' if not sourceonly else '單格來源／關層診斷','frames':frames};cat['versions'].append(version)
    path.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R045_R046_FIVE_VERSIONS_ON_EXISTING_VIEWER')

if __name__=='__main__':main()
