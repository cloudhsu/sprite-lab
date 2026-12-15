"""Record native PNG QC and existing-viewer data for R006/R007, without art changes."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from PIL import Image
import front_workflow_comparison as f
from finish_reference_trial import board

ROOT=f.ROOT;APP=f.APP;R6=APP/'research/experiments/R006';R7=APP/'research/experiments/R007'


def main():
    native=[R6/'BOX/final.png',R6/'NEAREST/final.png',R7/'A01/final.png'];qc=[]
    for p in native:
        im=Image.open(p).convert('RGBA');a=np.array(im);alpha=[int(v)for v in np.unique(a[:,:,3])];colors=len({tuple(v)for v in a.reshape(-1,4)if v[3]});box=im.getbbox()
        record={'path':p.relative_to(ROOT).as_posix(),'sha256':f.sha(p),'canvas':list(im.size),'alpha_values':alpha,'visible_colors':colors,'alpha_bbox':list(box),'safe_border':box[0]>0 and box[1]>0 and box[2]<128 and box[3]<128,'zero_transparent_RGB':bool(np.all(a[a[:,:,3]==0]==0))}
        record['status']='PASS'if im.size==(128,128)and alpha==[0,255]and colors<=32 and record['safe_border']and record['zero_transparent_RGB']else'FAIL';qc.append(record)
    # Actual independent native redraw replay and layer recomposition.
    source=json.loads((R7/'drawing-A01.json').read_bytes());replay,layers=f.pixel_paint.render(source)
    saved=Image.open(R7/'A01/final.png').convert('RGBA');combined=Image.new('RGBA',(128,128))
    for layer,_ in layers:combined.alpha_composite(Image.open(R7/'A01/layers'/(layer['id']+'.png')).convert('RGBA'))
    if replay.tobytes()!=saved.tobytes()or combined.tobytes()!=saved.tobytes():raise ValueError('Native redraw replay/layer mismatch')
    f.put(R6/'checks/native-qc.json',{'files':qc,'native_redraw_replay_equal':True,'saved_layers_recompose_equal':True,'limits':'Geometry/color/alpha only; not aesthetic or anatomy acceptance.'})
    checker=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py');calls=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        cmd=[sys.executable,str(checker),mode,*map(str,native)];p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8');calls.append({'mode':mode,'command':cmd,'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'files':3})
    f.put(R6/'checks/shared-qc.json',{'checker_sha256':f.sha(checker),'calls':calls,'file_mode_inspections':12,'not_applicable':['grid gutter: separate PNGs','animation/sequence/scale consistency: distinct static method drafts, no animation']})
    out=R6/'comparisons';out.mkdir(exist_ok=False)
    board(out/'sampler-pair.png',[('同B／BOX',native[0]),('同B／最近鄰',native[1])])
    board(out/'all-methods.png',[('BOX轉換',native[0]),('最近鄰轉換',native[1]),('AI從空白重畫',native[2])])
    board(out/'all-dark.png',[('BOX轉換',native[0]),('最近鄰轉換',native[1]),('AI從空白重畫',native[2])],bg='#252b3a')
    board(out/'native-stages.png',[(s,R7/'A01'/p)for s,p in [('色塊起形','01-base.png'),('明暗色群','02-shading.png'),('完整細節','03-details.png')]])
    board(out/'baseline-and-redraw.png',[('B／BOX底稿',native[0]),('看B重新畫',native[2])])
    statistics={'new_image_model_calls':0,'reused_generated_source_images':1,'independent_source_denominator':1,'conversion_strategy_outputs':2,'native_redraw_candidates':1,'shared_checker_calls':4,'file_mode_inspections':12,
        'mechanical_pngs_checked':3,'mechanical_pngs_passed':sum(q['status']=='PASS'for q in qc),'checker_flagged_invocations':sum(c['exit_code']==1 for c in calls),'checker_error_invocations':sum(c['exit_code']>1 for c in calls),
        'native_redraw_operations':102,'native_redraw_layers':10,'native_redraw_render_receipt':'../R007/A01/receipt.json','AI_reasoning_and_authoring_wall_time_seconds':'UNKNOWN','new_owner_acceptances':0,'new_owner_review_status':'NOT_REVIEWED',
        'limits':'R006 single-factor sampler comparison; R007 independent semantic redraw workflow, not an additional sampler arm. No new model samples or animations.'}
    f.put(R6/'statistics.json',statistics)
    url=lambda p:'../'+p.relative_to(APP).as_posix()
    rows=[]
    for mid,label,p in [('BOX','B原圖／BOX轉換',native[0]),('NEAREST','B原圖／最近鄰轉換',native[1]),('REDRAW','AI看B／空白原生畫布重畫',native[2])]:
        stages={s:url(R7/'A01'/name)if mid=='REDRAW'else url(p)for s,name in [('base','01-base.png'),('shading','02-shading.png'),('final','final.png')]}
        links={'契約':url(R7/'contract.json'if mid=='REDRAW'else R6/'contract.json'),'收據':url(R7/'A01/receipt.json'if mid=='REDRAW'else p.parent/'receipt.json')}
        if mid=='REDRAW':
            links['繪圖指令']=url(R7/'drawing-A01.json')
            for layer in source['layers']:links['圖層 '+layer['id']]=url(R7/'A01/layers'/(layer['id']+'.png'))
        rows.append({'id':mid,'label':label,'stages':stages,'links':links,'owner_label':'新方法候選，作者尚未驗收','role':'AI自行安排語意形狀，無底圖匯入或逐像素描摹；102操作／10層。'if mid=='REDRAW'else'同一B raw／固定P1色盤與座標，只換取樣方式；無局部修繪。'})
    (APP/'viewer/front-methods.json').write_text(json.dumps({'rounds':['R006','R007'],'methods':rows,'logical_source_grid':'UNKNOWN','owner_scope':'先前偏好B不自動接受這些新版本'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'native_pngs':3,'passes':statistics['mechanical_pngs_passed'],'flagged_checker_calls':statistics['checker_flagged_invocations'],'checker_errors':statistics['checker_error_invocations']}))


if __name__=='__main__':main()
