"""Apply the existing reviewer's two bounded corrections before C001 freeze."""
import json
from prepare import BASE,APP,read,save,sha

def main():
    changes=[]
    for p in [BASE/'WORKFLOW.md',BASE/'ASSESSMENT.md',BASE/'document.py',BASE/'presentation.py',APP/'EXPERIMENT_PLAN.md']:
        s=p.read_text('utf8');before=s
        s=s.replace('前臂分片','右臂前景分片').replace('前臂片','右臂前景片')
        if p in [BASE/'WORKFLOW.md',BASE/'document.py']:
            s=s.replace('L052以真實反例寫一個新主題','擬整理為L052，以真實反例寫一個新主題').replace('方法0.34／L052草稿','方法0.34／擬整理為L052')
        if s!=before:p.write_bytes(s.encode());changes.append({'path':p.relative_to(APP).as_posix(),'after_sha256':sha(p)})
    p=APP/'viewer/catalog.json';cat=read(p)
    for v in cat['versions']:
        if v['id'].startswith('R048-'):
            # This current reading projection is not frozen evidence.
            for key in ['label']:v[key]=v[key].replace('前臂片','右臂前景片')
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    save(BASE/'reviews/astra-package.json',{'source':'Actual existing /root/astra_art_review final response; root transcription','status':'APPROVED_NEGATIVE_RESULT_PACKAGE','reviewed':['outcome, workflow/statistics/assessment,transcribedreview','native3points,failedpreflight','threebackground F07prefixviews','firstbrowserselectorfailure andcorrected47decodedimages'], 'conditions_completed':[{'change':'Use rightarm foregroundpartition, not anatomicalforearm','files':changes},{'change':'Journal was unmade at review time: mark plannedL052 ratherthan existingdraft in frozenworkflow'}], 'approved_facts':'16controls+12ablations+4NA;extraF07pair=30PNG;0artcandidate;NW8notrun;327placementsnot64anatomypasses','not_claimed':'Correctactual3Dlimbdepth orownerartacceptance','owner_review':{'status':'NOT_REVIEWED'}})
    p=APP/'evidence/workflows/report-sources.json';assert any(v['method']=='R048' for v in read(p)['sources'])
    import sys;sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    print('R048_ASTRA_TWO_CORRECTIONS_APPLIED_BEFORE_FREEZE')

if __name__=='__main__':main()
