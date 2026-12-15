"""Produce R004/R005 readback, QC, comparison boards and existing-viewer data."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import reference_pixels as rp

ROOT=rp.ROOT;BASE=rp.BASE;R5=ROOT/'sprite-pixel-lab/research/experiments/R005';put=rp.put;sha=rp.sha
CHECKER=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')


def board(path,rows,bg='#eee9df',scale=3):
    w=128*scale;canvas=Image.new('RGBA',((w+28)*len(rows),w+74),bg);draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19)
    for i,(label,p)in enumerate(rows):
        im=Image.open(p).convert('RGBA').resize((w,w),Image.Resampling.NEAREST);canvas.alpha_composite(im,(i*(w+28)+14,0));draw.text((i*(w+28)+14,w+8),label,font=font,fill='#527272'if bg=='#252b3a'else'#203c42')
    canvas.convert('RGB').save(path)


def main():
    close=json.loads((BASE/'checks/close.json').read_bytes())
    if not close['active']or close['hold_restored_sha256']!=close['baseline_sha256']:raise ValueError('Hold not restored')
    native=[BASE/f'processed/{a}/{s}.png'for a in 'AB'for s in ['converted','retouched']]+[R5/f'{a}/{p}/final.png'for a in 'AB'for p in ['P0','P1']]
    mechanical=[]
    for p in native:
        im=Image.open(p).convert('RGBA');a=np.array(im);colors={tuple(v)for v in a.reshape(-1,4)if v[3]};box=im.getbbox()
        row={'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'canvas':list(im.size),'alpha_values':[int(x)for x in np.unique(a[:,:,3])],'visible_colors':len(colors),'alpha_bbox':list(box),'safe_border':box[0]>0 and box[1]>0 and box[2]<128 and box[3]<128,'transparent_rgb_zero':bool(np.all(a[a[:,:,3]==0]==0))}
        row['status']='PASS'if im.size==(128,128)and row['alpha_values']==[0,255]and len(colors)<=32 and row['safe_border']and row['transparent_rgb_zero']else'FAIL'
        mechanical.append(row)
    put(BASE/'checks/native-qc.json',{'scope':'8 static derived PNGs from 2 generated sources','files':mechanical,'limits':'Native grid/colors/edges only; no art, anatomy or animation acceptance.'})
    calls=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        args=[sys.executable,str(CHECKER),mode,*map(str,native)];r=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
        calls.append({'mode':mode,'command':args,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'files':len(native)})
    put(BASE/'checks/shared-qc.json',{'checker_path':str(CHECKER),'checker_sha256':sha(CHECKER),'calls':calls,'file_mode_inspections':32,'not_applicable':['grid-gutter: not sheets','scale-consistency/sequence-qc: distinct static style candidates, no animation'],'limits':'Exit0/no flags is not aesthetic or anatomical acceptance.'})
    receipts=[json.loads((BASE/'attempts'/j/'gui-result.json').read_bytes())for j in rp.ARMS.values()]
    put(BASE/'statistics.json',{'image_calls_attempted':2,'image_calls_returning_raw':2,'image_calls_no_image':0,'retry_calls':0,'full_reference_candidates':2,'derived_R004_converted':2,'derived_R004_retouched':2,'derived_R005_palette_candidates':4,'independent_model_sample_denominator':2,
        'tool_call_wall_ms':{r['job_id']:r['image_tool_elapsed_ms']for r in receipts},'total_image_tool_wall_ms':sum(r['image_tool_elapsed_ms']for r in receipts),'backend_compute_ms':'UNKNOWN','backing_image_model':'UNKNOWN',
        'mechanical_pngs_checked':8,'mechanical_pngs_passed':sum(r['status']=='PASS'for r in mechanical),'shared_checker_invocations':4,'shared_checker_flagged_invocations':sum(r['exit_code']==1 for r in calls),'shared_checker_errors':sum(r['exit_code']>1 for r in calls),
        'pipeline_exceptions':1,'pipeline_exception_scope':'R004 A retouch metadata path failure, recovered without changing PNG or rerunning a model; original precise patch duration UNKNOWN',
        'AI_review':'See per-round reviews/astra-results.json; not owner art acceptance','new_owner_accepted_candidates':0,'new_owner_not_reviewed_model_candidates':2,'historical_owner_rejected_candidates':1,'historical_rejection_scope':'R003 latest Q aesthetic only; R002 unreviewed',
        'success_definition':'Raw returned is tool completion only. No image model art success rate reported because owner has not reviewed new candidates.'})
    out=BASE/'comparisons';out.mkdir(exist_ok=False)
    old=ROOT/'sprite-pixel-lab/research/experiments/R003/A03/final.png'
    board(out/'old-and-new.png',[('舊Q版：作者否決',old),('A 一般2D參照',BASE/'processed/A/retouched.png'),('B 像素參照',BASE/'processed/B/retouched.png')])
    for stage in ['converted','retouched']:
        board(out/f'{stage}-pair.png',[(f'A {stage}',BASE/f'processed/A/{stage}.png'),(f'B {stage}',BASE/f'processed/B/{stage}.png')])
    board(out/'retouched-dark.png',[(f'{a} 局部修繪',BASE/f'processed/{a}/retouched.png')for a in 'AB'],bg='#252b3a')
    for arm in 'AB':board(out/f'{arm}-palette-comparison.png',[(f'{arm} P0 自適32色',R5/f'{arm}/P0/final.png'),(f'{arm} P1 保留藍色',R5/f'{arm}/P1/final.png')])
    board(out/'protected-pair.png',[(f'{a} 保留藍色色位',R5/f'{a}/P1/final.png')for a in 'AB'])
    board(out/'protected-dark.png',[(f'{a} 保留藍色色位',R5/f'{a}/P1/final.png')for a in 'AB'],bg='#252b3a')
    # High-resolution originals are displayed only as labeled previews, not native 128 sprites.
    canvas=Image.new('RGBA',(824,580),'#eee9df');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20)
    for i,(arm,j)in enumerate(rp.ARMS.items()):
        im=Image.open(BASE/'attempts'/j/'raw.png').convert('RGBA');box=im.getchannel('A').point(lambda v:255 if v>=128 else 0).getbbox();im=im.crop(box);im.thumbnail((380,520),Image.Resampling.LANCZOS);canvas.alpha_composite(im,(i*412+(412-im.width)//2,0));draw.text((i*412+22,535),f'{arm} 模型原參照縮覽／非原生格',font=font,fill='#203c42')
    canvas.convert('RGB').save(out/'raw-pair-preview.png')
    arms=[]
    for arm,j in rp.ARMS.items():
        r=json.loads((BASE/f'processed/{arm}/retouch.json').read_bytes());raw=json.loads((BASE/'attempts'/j/'gui-result.json').read_bytes())
        paths={'raw':BASE/'attempts'/j/'raw.png','converted':BASE/f'processed/{arm}/converted.png','retouched':BASE/f'processed/{arm}/retouched.png','protected':R5/f'{arm}/P1/final.png'}
        links={'來源與耗時':BASE/'attempts'/j/'gui-result.json','轉換座標':BASE/f'processed/{arm}/conversion.json','局改指令':BASE/f'recipes/{arm}-local-A01.json','修繪差異':BASE/f'processed/{arm}/patch-mask.png','保留色盤收據':R5/f'{arm}/P1/receipt.json'}
        url=lambda p:'../'+p.relative_to(ROOT/'sprite-pixel-lab').as_posix()
        arms.append({'id':arm,'label':arm+(' 一般2D參照'if arm=='A'else' 像素風參照'),'owner_label':'作者尚未驗收',**{k:url(p)for k,p in paths.items()},'metrics':f"產圖{raw['image_tool_elapsed_ms']/1000:.3f}秒 · R004局改{r['changed_pixels']}像素／{r['operations']}操作。R005只改色盤，未重畫，未做動畫。",'links':{k:url(p)for k,p in links.items()}})
    url='../research/experiments/R003/A03/final.png';arms.append({'id':'control','label':'舊Q版失敗案例','owner_label':'作者已否決造型','raw':url,'converted':url,'retouched':url,'protected':url,'metrics':'直接工具畫，0產圖。人物76px；新圖約100px，比例也不同，屬歷史失敗比較。','links':{'作者回饋':'../research/experiments/R003/amendments/OWNER-REVIEW-20261215.json'}})
    (ROOT/'sprite-pixel-lab/viewer/reference-trial.json').write_text(json.dumps({'rounds':['R004','R005'],'arms':arms},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'pngs_checked':len(native),'passes':sum(x['status']=='PASS'for x in mechanical),'flags':sum(c['exit_code']==1 for c in calls),'boards':9}))


if __name__=='__main__':main()
