"""Trace the exact old front-classification path before selecting a repair."""
from pathlib import Path
import hashlib,json,sys,importlib.util
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_cdt,label
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    for n in ['prestudy','inputs','contracts','checks','reviews','layers','composites','previews','sequences']:(BASE/n).mkdir(exist_ok=True)
    idx=read(APP/'evidence/experiments/R048/inputs/source-index.json');case=next(v for v in idx['topology_frames'] if v['direction']=='NW' and v['id']=='F07');recipe=read(APP/case['recipe']);p14=APP/'evidence/experiments/R014'
    complete=Image.open(APP/recipe['complete_RIGHT_source_preserved']).convert('RGBA');a=np.asarray(complete);data=np.load(p14/'guides/F07/depth-ids.npz');present=data['right_ids']>0;front=present&(data['body_ids']>0)&(data['right_depth']>data['body_depth']+1e-8);back=present&~front
    sys.path.insert(0,str(APP/'tools'));spec=importlib.util.spec_from_file_location('r014_depth_labels',p14/'compose_atlas.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    classes,vis=module.depth_labels('F07',np.where(a[:,:,3]>=40,a[:,:,3],0).astype('uint8'))
    px,py=recipe['RIGHT_registration']['whole_translation_xy'];assert [px,py]==[-24,-13]
    b=np.asarray(Image.open(p14/'formal-layers/R014-V004/F07/RIGHT-back.png').convert('RGBA'));f=np.asarray(Image.open(p14/'formal-layers/R014-V004/F07/RIGHT-front.png').convert('RGBA'));full=np.asarray(Image.open(p14/'formal-layers/R014-V004/F07/RIGHT-complete-registered.png').convert('RGBA'));assert np.array_equal(b.astype('uint16')+f.astype('uint16'),full.astype('uint16'))
    rawfront=a.copy();rawfront[~classes]=0;rawback=a.copy();rawback[classes]=0
    for pixels,actual in [(rawfront,f),(rawback,b)]:
        image=Image.new('RGBA',(1254,1254));image.alpha_composite(Image.fromarray(pixels),(px,py));assert np.array_equal(np.asarray(image),actual)
    fd,fi=distance_transform_cdt(~front,metric='chessboard',return_indices=True);bd,bi=distance_transform_cdt(~back,metric='chessboard',return_indices=True)
    points=[]
    for x,y in [(631,540),(631,542),(632,544)]:
        sx,sy=x-px,y-py;fy,fx=map(int,fi[:,sy,sx]);by,bx=map(int,bi[:,sy,sx]);assert classes[sy,sx]
        points.append({'final_xy':[x,y],'before_translation_xy':[sx,sy],'registered_RIGHT_front_RGBA':f[y,x].tolist(),'complete_source_RGBA':a[sy,sx].tolist(),'direct_guide_right_present':bool(present[sy,sx]),'direct_guide_front':bool(front[sy,sx]),'nearest_front_Chebyshev_distance':int(fd[sy,sx]),'one_nearest_front_seed_xy':[fx,fy],'front_seed_depths':{'right':float(data['right_depth'][fy,fx]),'body':float(data['body_depth'][fy,fx])},'nearest_back_Chebyshev_distance':int(bd[sy,sx]),'one_nearest_back_seed_xy':[bx,by],'actual_class':'RIGHT-front','nearest_seed_not_unique_claim':True})
    body=np.asarray(Image.open(APP/next(v['source'] for v in recipe['layers'] if v['id']=='BODY-old-pauldron-cleared')).convert('RGBA'))
    rgb=body[:,:,:3].astype('int16');roi=np.zeros(body.shape[:2],bool);roi[505:580,580:655]=True;eligible=roi&(body[:,:,3]>=200)&(rgb.mean(2)>=85)&(np.ptp(rgb,axis=2)<=40);lab,n=label(eligible,np.ones((3,3)))
    candidates=[]
    for number in range(1,n+1):
        yy,xx=np.where(lab==number)
        if len(xx)>=10:candidates.append({'label':number,'pixels':len(xx),'bbox':[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],'seed_points_present':[bool(lab[y,x]==number) for x,y in [(631,540),(631,542),(632,544)]],'centroid':[float(xx.mean()),float(yy.mean())]})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',17);board=Image.new('RGBA',(1440,550),'#007f7f');box=(575,495,665,590)
    # False-color masks are explicitly diagnostic and cannot enter final art.
    views=[('BODY原像素',body),('完整右臂／整層定位後',full),('原前景分片',f)]
    diagnostic=np.zeros_like(body);diagnostic[eligible]=[255,190,30,255];views.append(('待審金屬條件／非成品',diagnostic))
    for i,(name,arr) in enumerate(views):
        bg=Image.new('RGBA',(1254,1254),'#007f7f');bg.alpha_composite(Image.fromarray(arr));board.alpha_composite(bg.crop(box).resize((360,380),Image.Resampling.NEAREST),(i*360,50));ImageDraw.Draw(board).text((i*360+5,8),name,font=font,fill='white')
    board.save(BASE/'prestudy/source-and-proposed-core4x.png');Image.fromarray(eligible.astype('uint8')*255).save(BASE/'prestudy/proposed-neutral-core-mask1254.png')
    files=[]
    for p in [APP/case['recipe'],APP/case['image'],APP/'evidence/experiments/R048/checkpoints/C001/inventory.json',APP/'evidence/experiments/R048/reviews/astra-final.json',p14/'compose_atlas.py',p14/'assemble_registered.py',p14/'guides/F07/depth-ids.npz',p14/'guides/F07/RIGHT-front-mask.png',p14/'model/F07-mesh.json',p14/'model/F07-landmarks.json',APP/recipe['complete_RIGHT_source_preserved'],p14/'formal-layers/R014-V004/F07/RIGHT-complete-registered.png',p14/'formal-layers/R014-V004/F07/RIGHT-front.png',p14/'formal-layers/R014-V004/F07/RIGHT-back.png',*(APP/v['source'] for v in recipe['layers'])]:files.append({'path':p.relative_to(APP).as_posix(),'sha256':sha(p)})
    save(BASE/'prestudy/source-trace.json',{'status':'EXPLORATORY_NO_ART_CANDIDATE','source_commit':'f7fed927d49937305f68b0363c17cc5e7ee9346d','fixed_case':case,'historical_visibility_reproduced':vis,'front_and_back_exactly_reproduce_original_registered_parts':True,'sum_of_registered_original_parts_reconstructs_full_RGBA_uint16':True,'whole_arm_translation_xy':[px,py],'points':points,'proposed_core_selection':'BODYnativeROI[580,505,655,580),alpha>=200,meanRGB>=85,spread<=40; connectedcomponent identity requiresvisualreview. No maskediting fromfuturecandidate.','proposed_components':candidates,'inputs':files,'inference_limit':'A3Dproxy label or nearestseed identifies classificationpath, notactual generatedclothdepth; finalpointtranslations do not turn guideintoart','art_candidates':0,'image_calls':0})
    print(json.dumps({'status':'PRESTUDY_SOURCE_TRACE_REPLAYED','points':points,'components':candidates}))

if __name__=='__main__':main()
