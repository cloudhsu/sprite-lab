"""R005 zero-generation paired palette experiment; raw refs reused by hash."""
from pathlib import Path
import hashlib
import json
import time
import numpy as np
from PIL import Image
import reference_pixels as rp

ROOT=rp.ROOT;BASE=ROOT/'sprite-pixel-lab/research/experiments/R005'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
put=rp.put


def main():
    if BASE.exists():raise ValueError('Fresh R005 only')
    sources=[]
    for arm,job in rp.ARMS.items():
        p=rp.BASE/'attempts'/job/'raw.png';sources.append({'arm':arm,'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)})
    put(BASE/'contract.json',{'id':'PIXEL-R005','date':'2026-12-15','hypothesis':'Two reserved blue palette entries may preserve small iris identity colors lost in global median-cut allocation.',
        'sources':sources,'fixed':['same raw refs, alpha bbox, BOX reduction and static transform as R004','128x128, threshold128, max32 visible colors, no dither','same fixed-palette Pillow remapping for P0/P1; no local repaint'],
        'variable':'P0 adaptive32 palette versus P1 adaptive30 plus proposed shadow blue [55,90,145] and light blue [115,165,210]',
        'budget':{'image_model_calls':0,'candidates':4,'iterations':1},'stop':'Keep failures/side effects; no anatomy repair, no animation expansion, no extra palette tuning in this round',
        'criteria':['count blue-dominant iris pixels in declared small eye ROIs','check native appearance for new blue casts on armor/hair/skin','32 colors/binary alpha/transform equality and pixel replay'],
        'eye_rois_inclusive':{'A':[59,35,72,38],'B':[58,36,71,39]},
        'limits':['Two existing sources, not four independent model samples','Palette color choices are exploratory, not an accepted art bible','P0 reuses adaptive32 colors but both P0/P1 explicitly remap; R004 median-cut output is not assumed pixel-identical to P0'],
        'tool_sha256':sha(__file__),'pillow':Image.__version__,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    metrics=[]
    for row in sources:
        arm=row['arm'];t=json.loads((rp.BASE/f'processed/{arm}/conversion.json').read_bytes())['transform']
        raw=Image.open(ROOT/row['path']).convert('RGBA');reduced=raw.crop(t['source_alpha_bbox']).resize(t['resized_size'],Image.Resampling.BOX)
        a=np.array(reduced);visible=a[:,:,3]>=128;strip=Image.fromarray(a[:,:,:3][visible][None,:,:])
        for mode,n in [('P0',32),('P1',30)]:
            start=time.perf_counter();adaptive=strip.quantize(colors=n,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
            palette=adaptive.getpalette()[:n*3]
            if mode=='P1':palette += [55,90,145,115,165,210]
            # Fill unused slots with an existing entry, never extra unique black.
            palette += palette[:3]*((768-len(palette))//3)
            pal=Image.new('P',(1,1));pal.putpalette(palette)
            mapped=np.array(strip.quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB'))[0]
            pixels=np.zeros_like(a);pixels[:,:,:3][visible]=mapped;pixels[:,:,3][visible]=255
            final=Image.new('RGBA',(128,128));final.paste(Image.fromarray(pixels),t['translation'])
            dest=BASE/arm/mode;dest.mkdir(parents=True);final.save(dest/'final.png');rp.previews(final,dest,'final')
            put(dest/'palette.json',{'palette_rgb':[palette[i:i+3]for i in range(0,96,3)],'mode':mode,'role':'automatic color mapping, not redraw'})
            full=np.array(final);x0,y0,x1,y1=({'A':[59,35,72,38],'B':[58,36,71,39]})[arm]
            rgb=full[y0:y1+1,x0:x1+1,:3].astype(int);blue=(rgb[:,:,2]-rgb[:,:,0]>=25)&(rgb[:,:,2]-rgb[:,:,1]>=10)
            # Replay the same palette against untouched source strip.
            replay=np.array(strip.quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB'))[0]
            record={'arm':arm,'mode':mode,'source_sha256':row['sha256'],'transform':t,'file_sha256':sha(dest/'final.png'),'visible_colors':len({tuple(p)for p in full.reshape(-1,4)if p[3]}),
                'alpha_values':[int(x)for x in np.unique(full[:,:,3])],'blue_dominant_pixels_in_eye_roi':int(blue.sum()),'color_count_is_not_iris_semantic_validation':True,
                'mapped_pixels_replay_equal':bool(np.array_equal(mapped,replay)),'tool_elapsed_seconds':time.perf_counter()-start,'operator':'automatic fixed-palette mapping; no AI pixel edit','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
            put(dest/'receipt.json',record);metrics.append(record)
    put(BASE/'metrics.json',metrics)
    print(json.dumps([{'arm':m['arm'],'mode':m['mode'],'eye_blue_pixels':m['blue_dominant_pixels_in_eye_roi'],'colors':m['visible_colors']}for m in metrics]))


if __name__=='__main__':main()
