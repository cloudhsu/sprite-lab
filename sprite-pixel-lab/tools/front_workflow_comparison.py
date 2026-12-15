"""R006 sampler comparison / R007 blank-canvas B-reference redraw, no image model."""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np
from PIL import Image
import pixel_paint
import reference_pixels

ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab'
RAW=APP/'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png'
PAL=APP/'research/experiments/R005/B/P1/palette.json'
TRANSFORM=APP/'research/experiments/R004/processed/B/conversion.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as f:f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def inputs():return [{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in [RAW,PAL,TRANSFORM]]


def samplers():
    b=APP/'research/experiments/R006'
    if b.exists():raise ValueError('Fresh round only')
    t=json.loads(TRANSFORM.read_bytes())['transform'];colors=json.loads(PAL.read_bytes())['palette_rgb']
    put(b/'contract.json',{'id':'PIXEL-R006','date':'2026-12-15','status':'FROZEN_BEFORE_PROCESSING','hypothesis':'Nearest sampling may preserve B pixel-style color clusters differently than area averaging.',
        'inputs':inputs(),'fixed':['B raw hash','same source bbox/39x100 fit/translation[44,16]/128x128 canvas','same R005 B P1 32-entry palette and fixed palette remapping','alpha threshold128, no dither, no local edits'],
        'variable':'resampler only: BOX versus NEAREST; no phase shift or registration search','budget':{'new_image_calls':0,'methods':2,'runs_per_method':1,'repair_revisions':0},
        'criteria':['baseline BOX pixel-replay equals R005 B P1','native view face/material/silhouette/weapon continuity','binary alpha/max32 colors/canvas and source bytes','record all checker flags'],
        'stops':['no manual phase alignment or per-component scaling','no mask/retouch to hide bad sampling','no animation expansion'],
        'limits':'One B source; nearest is sampling, not logical-grid reconstruction or AI redraw. Source logical grid UNKNOWN.',
        'tool_sha256':sha(__file__),'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    palette=[v for c in colors for v in c];palette+=palette[:3]*224;pal=Image.new('P',(1,1));pal.putpalette(palette)
    result=[]
    for name,resample in [('BOX',Image.Resampling.BOX),('NEAREST',Image.Resampling.NEAREST)]:
        start=time.perf_counter();source=Image.open(RAW).convert('RGBA');small=source.crop(t['source_alpha_bbox']).resize(t['resized_size'],resample)
        a=np.array(small);visible=a[:,:,3]>=128;strip=Image.fromarray(a[:,:,:3][visible][None,:,:]);mapped=np.array(strip.quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB'))[0]
        pixels=np.zeros_like(a);pixels[:,:,:3][visible]=mapped;pixels[:,:,3][visible]=255;im=Image.new('RGBA',(128,128));im.paste(Image.fromarray(pixels),t['translation'])
        dest=b/name;dest.mkdir();im.save(dest/'final.png');reference_pixels.previews(im,dest,'final')
        record={'method':name,'source_sha256':sha(RAW),'palette_sha256':sha(PAL),'transform':t,'output_sha256':sha(dest/'final.png'),'visible_colors':len({tuple(p)for p in np.array(im).reshape(-1,4)if p[3]}),'tool_elapsed_seconds':time.perf_counter()-start,'new_image_calls':0,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
        put(dest/'receipt.json',record);result.append(record)
    box=Image.open(b/'BOX/final.png').convert('RGBA');old=Image.open(APP/'research/experiments/R005/B/P1/final.png').convert('RGBA')
    if box.tobytes()!=old.tobytes():raise ValueError('Fixed BOX baseline did not reproduce')
    a=np.array(box);c=np.array(Image.open(b/'NEAREST/final.png'));mask=np.any(a!=c,axis=2);Image.fromarray((mask*255).astype('uint8')).save(b/'difference-mask.png')
    eye=(slice(36,40),slice(58,72));blue=lambda rgb:((rgb[:,:,2].astype(int)-rgb[:,:,0]>=25)&(rgb[:,:,2].astype(int)-rgb[:,:,1]>=10)&(rgb[:,:,3]>0))
    put(b/'metrics.json',{'BOX_baseline_pixels_equal_R005_B_P1':True,'changed_pixels':int(mask.sum()),'alpha_changed_pixels':int((a[:,:,3]!=c[:,:,3]).sum()),'blue_dominant_eye_ROI_pixels':{'BOX':int(blue(a[eye]).sum()),'NEAREST':int(blue(c[eye]).sum())},'limits':'Color count in ROI is not anatomical iris recognition','runs':result})
    print(json.dumps({'round':'R006','baseline_replayed':True,'changed_pixels':int(mask.sum())}))


def drawing():
    colors=json.loads(PAL.read_bytes())['palette_rgb'];p={f'c{i:02}':c+[255]for i,c in enumerate(colors)};layers=[]
    def layer(name,kind='body'):
        v={'id':name,'kind':kind,'operations':[]};layers.append(v);return v['operations']
    def poly(ops,color,points,stage=1,outline=None):
        o={'tool':'polygon','color':color,'points':points,'stage':stage}
        if outline:o['outline']=outline
        ops.append(o)
    def line(ops,color,points,stage=3,width=1):ops.append({'tool':'line','color':color,'points':points,'stage':stage,'width':width})
    def rect(ops,color,box,stage=3):ops.append({'tool':'rect','color':color,'box':box,'stage':stage})
    def dots(ops,color,points):ops.append({'tool':'pixels','color':color,'points':points,'stage':3})
    # All coordinates below are root-AI authored semantic shapes. No raster tracing/import.
    legs=layer('trousers-and-boots')
    poly(legs,'c19',[[55,75],[74,75],[75,89],[77,102],[69,103],[66,87],[63,87],[61,103],[53,102],[54,88]],outline='c28')
    poly(legs,'c14',[[56,79],[62,80],[60,94],[55,95]],2)
    poly(legs,'c22',[[65,80],[68,82],[71,98],[68,100],[65,87]],2)
    poly(legs,'c15',[[71,79],[74,80],[73,92],[69,91]],2)
    line(legs,'c12',[[55,85],[58,87],[60,87]],2);line(legs,'c12',[[70,90],[73,92],[74,92]],2)
    for points in [[[54,98],[62,98],[62,109],[63,112],[62,115],[51,115],[51,112],[53,108]],[[69,98],[77,98],[77,109],[80,112],[80,115],[68,115],[68,111],[69,108]]]:poly(legs,'c19',points,outline='c28')
    poly(legs,'c14',[[54,100],[60,100],[59,109],[54,111],[52,112],[60,112],[61,113],[52,113]],2)
    poly(legs,'c14',[[70,100],[75,100],[75,109],[78,112],[70,112]],2)
    rect(legs,'c12',[54,99,61,100]);rect(legs,'c12',[70,99,76,100]);line(legs,'c09',[[54,101],[61,101]]);line(legs,'c09',[[70,101],[76,101]])
    line(legs,'c28',[[51,114],[61,114]]);line(legs,'c28',[[69,114],[79,114]])
    body=layer('coat')
    poly(body,'c20',[[57,49],[61,47],[69,47],[74,50],[75,63],[72,69],[74,77],[68,80],[65,78],[63,78],[57,80],[52,77],[55,67],[54,58]],outline='c28')
    poly(body,'c24',[[57,54],[60,56],[59,66],[56,70],[54,76],[59,77]],2)
    poly(body,'c19',[[67,53],[71,51],[74,56],[71,66],[69,68],[70,75],[67,78]],2)
    poly(body,'c21',[[59,53],[62,51],[63,65],[58,66]],2)
    line(body,'c09',[[63,52],[63,64],[62,67]],2);line(body,'c07',[[54,75],[59,77],[63,76]]);line(body,'c07',[[66,76],[70,77],[73,75]])
    arms=layer('sleeves-and-bracers')
    poly(arms,'c20',[[54,51],[58,53],[56,61],[54,64],[52,69],[48,67],[49,61],[50,55]],outline='c28')
    poly(arms,'c20',[[73,51],[77,53],[78,60],[80,65],[80,69],[75,70],[74,64],[72,58]],outline='c28')
    poly(arms,'c23',[[52,57],[54,56],[54,61],[51,65],[49,65]],2)
    poly(arms,'c23',[[75,56],[76,59],[75,64],[78,66],[77,69],[74,64]],2)
    poly(arms,'c09',[[49,65],[53,67],[52,74],[47,74],[47,70]],outline='c28')
    poly(arms,'c07',[[49,67],[51,68],[50,72],[48,72]],2);line(arms,'c03',[[49,67],[50,67],[49,71]],2);line(arms,'c13',[[48,73],[52,73]])
    poly(arms,'c09',[[76,65],[80,65],[81,73],[77,75],[75,69]],outline='c28')
    poly(arms,'c07',[[77,66],[79,66],[79,72],[77,72]],2);line(arms,'c03',[[77,66],[78,66],[78,71]],2);line(arms,'c13',[[77,73],[80,72]])
    belt=layer('belt-and-buckle');poly(belt,'c11',[[55,67],[73,67],[73,70],[54,71]],outline='c28');line(belt,'c08',[[55,68],[61,68]]);rect(belt,'c04',[62,67,67,71]);rect(belt,'c28',[63,68,66,70]);rect(belt,'c11',[64,68,65,69]);dots(belt,'c03',[[63,67],[64,67],[62,68]])
    collar=layer('neck-and-collar')
    poly(collar,'c02',[[61,44],[69,44],[69,50],[65,53],[61,50]],outline='c28')
    poly(collar,'c05',[[61,46],[65,48],[69,46],[68,50],[65,51],[62,49]],2)
    poly(collar,'c19',[[58,47],[62,49],[65,51],[68,49],[71,47],[70,54],[66,56],[63,55],[59,52]],outline='c28')
    line(collar,'c07',[[58,48],[61,50],[63,50],[64,54]]);line(collar,'c07',[[70,48],[68,50],[66,50],[66,54]])
    shoulder=layer('pauldrons')
    poly(shoulder,'c09',[[53,49],[57,49],[60,52],[59,55],[55,57],[50,55],[50,52]],outline='c28')
    poly(shoulder,'c09',[[72,49],[76,49],[79,52],[79,55],[75,57],[70,55],[69,52]],outline='c28')
    poly(shoulder,'c07',[[53,50],[56,50],[58,52],[56,54],[52,53]],2);poly(shoulder,'c07',[[73,50],[75,50],[77,52],[76,54],[72,53]],2)
    line(shoulder,'c03',[[52,51],[54,50],[56,50]]);line(shoulder,'c03',[[72,51],[74,50],[76,51]])
    line(shoulder,'c12',[[51,54],[55,56],[59,54]]);line(shoulder,'c12',[[71,54],[75,56],[78,54]])
    weapon=layer('lowered-straight-sword','weapon')
    rect(weapon,'c28',[46,77,49,84],1);rect(weapon,'c14',[47,78,48,82],2);line(weapon,'c07',[[47,79],[48,79]]);line(weapon,'c07',[[47,81],[48,81]])
    poly(weapon,'c07',[[46,84],[49,84],[49,105],[47,110],[45,106],[45,85]],outline='c28');poly(weapon,'c00',[[46,85],[47,85],[47,106],[46,105]],2);line(weapon,'c09',[[48,86],[48,104]],2)
    poly(weapon,'c09',[[44,82],[51,82],[51,85],[44,85]],outline='c28');line(weapon,'c03',[[45,83],[49,83]])
    hands=layer('right-grip-and-empty-left')
    poly(hands,'c02',[[48,74],[51,75],[52,77],[50,79],[49,77],[48,79],[46,78],[46,76]],outline='c28');line(hands,'c05',[[47,76],[48,76],[49,77]],2);dots(hands,'c04',[[50,76],[50,77]])
    poly(hands,'c02',[[78,74],[81,74],[82,76],[82,79],[80,81],[78,79],[77,76]],outline='c28');line(hands,'c05',[[80,77],[80,79]]);dots(hands,'c04',[[78,75],[79,75],[78,77]])
    face=layer('face-and-eyes')
    poly(face,'c05',[[52,34],[55,33],[56,39],[54,41],[52,38]],outline='c28');poly(face,'c05',[[76,33],[79,34],[79,38],[76,41],[75,36]],outline='c28')
    poly(face,'c02',[[54,30],[57,28],[72,28],[76,32],[77,38],[75,42],[69,46],[65,47],[60,45],[56,42],[54,38]],outline='c28')
    poly(face,'c05',[[54,33],[57,34],[57,40],[61,44],[65,46],[60,44],[56,41],[54,37]],2);poly(face,'c04',[[73,33],[75,34],[75,39],[73,42],[69,44],[73,40]],2)
    line(face,'c28',[[56,36],[58,35],[61,36]]);line(face,'c28',[[69,36],[72,35],[74,36]])
    poly(face,'c28',[[56,37],[62,37],[61,40],[57,40]],3);poly(face,'c28',[[69,37],[75,37],[74,40],[70,40]],3)
    rect(face,'c00',[57,38,60,39]);rect(face,'c00',[70,38,73,39]);rect(face,'c30',[59,38,60,39]);rect(face,'c30',[71,38,72,39]);dots(face,'c31',[[60,39],[72,39]]);dots(face,'c00',[[59,38],[71,38]])
    dots(face,'c05',[[65,41],[66,41]]);line(face,'c11',[[64,44],[67,44]]);dots(face,'c04',[[64,45],[66,45]])
    hair=layer('hair-clusters')
    poly(hair,'c07',[[49,31],[51,26],[49,25],[54,23],[53,20],[59,21],[58,18],[64,19],[64,16],[68,18],[73,18],[72,21],[77,22],[79,26],[78,27],[81,30],[79,31],[81,33],[78,34],[78,37],[75,35],[74,38],[72,33],[70,36],[69,32],[65,37],[64,32],[60,35],[59,32],[55,36],[54,33],[50,35],[51,32]],outline='c28')
    poly(hair,'c03',[[52,29],[55,24],[60,23],[58,26],[55,28],[54,32]],2)
    poly(hair,'c00',[[56,22],[62,22],[59,25],[56,26]],2)
    poly(hair,'c00',[[61,21],[65,18],[69,20],[66,23],[61,27],[58,30]],2)
    poly(hair,'c03',[[67,22],[72,21],[75,24],[71,25],[67,29],[65,34],[65,30]],2)
    poly(hair,'c00',[[70,23],[72,22],[75,24],[73,26],[70,28],[68,32]],2)
    poly(hair,'c09',[[54,29],[57,27],[55,32],[52,33]],2)
    poly(hair,'c09',[[62,26],[65,24],[64,29],[61,32],[59,33]],2)
    poly(hair,'c09',[[73,27],[76,26],[78,29],[76,31],[74,34]],2)
    line(hair,'c12',[[55,24],[58,23],[61,22]],2);line(hair,'c12',[[60,30],[63,27],[65,24]],2);line(hair,'c12',[[72,30],[74,27],[76,26]],2)
    line(hair,'c03',[[50,30],[52,28]]);line(hair,'c03',[[75,22],[77,24],[78,26]]);dots(hair,'c00',[[64,18],[65,19],[66,19],[57,24],[58,24]])
    return {'id':'PIXEL-R007-B-REFERENCE-REDRAW-A01','canvas':[128,128],'palette':p,'reference_role':'B raw visual reference only; all semantic geometry and integer operations authored by root AI, no image import or pixel tracing','layers':layers}


def redraw():
    b=APP/'research/experiments/R007'
    if b.exists():raise ValueError('Fresh round only')
    put(b/'contract.json',{'id':'PIXEL-R007','date':'2026-12-15','status':'FROZEN_BEFORE_DRAW','hypothesis':'An explicit native redraw guided by preferred B may retain readable semantic details, at the cost of authoring time and possible geometry/style drift.',
        'inputs':inputs(),'method':'root AI authors new native semantic polygons/lines/pixels from blank canvas through existing pixel_paint; no raster copying, tracing, underlay or generated image',
        'fixed_task':['same B identity/front standing/right sword/empty left','128x128 canvas/ground y116','same R005 B P1 32-color palette','target hair-to-sole height100; actual measured by native body layers'],
        'comparison':'Separate workflow exploration versus R006 conversion; not a single-factor resampler comparison because geometry and color-group decisions are reauthored.',
        'budget':{'image_model_calls':0,'initial_drawings':1,'max_review_revisions':1},'criteria':['native1x/4x appeal and identity','connected shoulders/arms/right grip and empty left','blade/grip alignment','fixed ground and no clipping','command/layer replay, binary alpha/max32 colors'],
        'stop':['At most one scoped review revision; retain failed native draft','No per-part rescale/shortened sword/hand transfer to pass checks','No new pose/direction animation'],
        'operator':'root AI, not Luna image-generation role','renderer_sha256':sha(Path(pixel_paint.__file__)),'author_script_sha256':sha(__file__),
        'timing':'Pillow render time recorded; full AI reasoning/authoring time UNKNOWN, no claim of end-to-end throughput','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    source=drawing();put(b/'drawing-A01.json',source);receipt=pixel_paint.export(b/'drawing-A01.json',b/'A01');reference_pixels.previews(Image.open(b/'A01/final.png').convert('RGBA'),b/'A01','final')
    print(json.dumps({'round':'R007','operations':receipt['command_count'],'layers':receipt['layer_count'],'body_height':receipt['measured_body_height_px']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['samplers','redraw']);a=p.parse_args()
    if a.command=='samplers':samplers()
    else:redraw()
