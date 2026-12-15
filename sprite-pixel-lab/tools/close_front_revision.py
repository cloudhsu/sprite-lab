"""Retain R007 A02 QC, comparison boards and current-viewer pointers."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import front_workflow_comparison as f
from finish_reference_trial import board


def main():
    root=f.ROOT;app=f.APP;r6=app/'research/experiments/R006';r7=app/'research/experiments/R007'
    a=np.array(Image.open(r7/'A02/final.png').convert('RGBA'));receipt=json.loads((r7/'A02/receipt.json').read_bytes());source=json.loads((r7/'drawing-A02.json').read_bytes());replay,layers=f.pixel_paint.render(source);combined=Image.new('RGBA',(128,128))
    for l,_ in layers:combined.alpha_composite(Image.open(r7/'A02/layers'/(l['id']+'.png')).convert('RGBA'))
    if replay.tobytes()!=combined.tobytes()or replay.tobytes()!=Image.open(r7/'A02/final.png').convert('RGBA').tobytes():raise ValueError('Replay/layers mismatch')
    colors=len({tuple(p)for p in a.reshape(-1,4)if p[3]});checker=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py');calls=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        cmd=[sys.executable,str(checker),mode,str(r7/'A02/final.png')];p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8');calls.append({'mode':mode,'command':cmd,'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'files':1})
    f.put(r7/'checks/A02-qc.json',{'visible_colors':colors,'alpha_values':[int(v)for v in np.unique(a[:,:,3])],'canvas':[128,128],'replay_equal':True,'layers_recompose_equal':True,'body_height_px':receipt['measured_body_height_px'],'calls':calls,'checker_sha256':f.sha(checker),'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    for bg,name in [('#eee9df','all-methods-A02.png'),('#252b3a','all-dark-A02.png')]:board(r6/'comparisons'/name,[('BOX轉換',r6/'BOX/final.png'),('最近鄰轉換',r6/'NEAREST/final.png'),('AI從空白重畫A02',r7/'A02/final.png')],bg=bg)
    board(r6/'comparisons/native-stages-A02.png',[(s,r7/'A02'/p)for s,p in [('色塊起形','01-base.png'),('明暗色群','02-shading.png'),('完整細節','03-details.png')]])
    board(r6/'comparisons/baseline-and-redraw-A02.png',[('B／BOX轉換',r6/'BOX/final.png'),('看B重新畫A02',r7/'A02/final.png')])
    p=app/'viewer/front-methods.json';d=json.loads(p.read_bytes());redraw=next(m for m in d['methods']if m['id']=='REDRAW')
    redraw['stages']={k:v.replace('/A01/','/A02/')for k,v in redraw['stages'].items()};redraw['links']={k:v.replace('/A01/','/A02/').replace('drawing-A01.json','drawing-A02.json')for k,v in redraw['links'].items()};redraw['links']['握柄修訂範圍']='../research/experiments/R007/revision-A02.json';redraw['links']['保留A01']='../research/experiments/R007/A01/final.png';redraw['role']='AI自行安排語意形狀，無底圖匯入或逐像素描摹；A02共103操作／10層，握柄局改15像素、區外0變動。'
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=app/'viewer/index.html';s=p.read_text(encoding='utf-8').replace('以102個格點操作重新安排輪廓與色群','以格點操作重新安排輪廓與色群（首稿102操作，握柄修訂A02後103操作）');p.write_text(s,encoding='utf-8',newline='\n')
    f.put(r6/'statistics-amendment-A02.json',{'scope':'Append sole R007 grip revision, no model call','unique_reused_raw_sources':1,'new_image_calls':0,'R006_sampling_candidates':2,'R007_native_drawings':1,'R007_review_revisions':1,'R007_latest_operations':103,'R007_layers':10,'R007_local_changed_pixels':15,'R007_outside_ROI_changes':0,'mechanical_unique_PNGs_including_preserved_A01':4,'checker_invocations_total':8,'file_mode_inspections_total':16,'new_checker_flagged_invocations':sum(c['exit_code']==1 for c in calls),'new_checker_errors':sum(c['exit_code']>1 for c in calls),'new_owner_art_acceptances':0,'operator_wall_time':'UNKNOWN; tool render timing not full AI authoring time'})
    print(json.dumps({'A02_visible_colors':colors,'replay_equal':True,'layer_recompose_equal':True,'shared_checker_flags':sum(c['exit_code']==1 for c in calls)}))


if __name__=='__main__':main()
