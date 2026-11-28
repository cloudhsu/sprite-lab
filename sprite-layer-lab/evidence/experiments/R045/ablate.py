"""One source-preserving top-cap ablation; no candidate repair."""
import copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from register import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    contract=read(BASE/'contracts/trial-v1.json')
    assert sha(BASE/'contracts/trial-v1.json')=='b9f3a31eda0f4005dab998d360f33b702a0976bf8fc6d5376e7ac84fba9ea9f1'
    for v in contract['inputs']:
        assert sha(APP/v['path'])==v['sha256'],v['path']
        if 'copy' in v:assert sha(BASE/v['copy'])==v['sha256']
    recipe=read(APP/contract['fixed_case']['recipe']);assert len(recipe['layers'])==6
    top=recipe['layers'][-1];assert top['id']=='NEW-PAULDRON-above-sleeve'
    for d in ['diagnostics','composites','checks']:(BASE/d).mkdir(exist_ok=True)
    control,log=compose_locked(recipe,APP);parent=next(v for v in contract['inputs'] if v['path'].endswith('/NE-F03.png'))
    assert np.array_equal(np.asarray(control),np.asarray(Image.open(APP/parent['path']).convert('RGBA')))
    omitted=copy.deepcopy(recipe);omitted['layers']=omitted['layers'][:-1];omitted['id']='R045-NE-F03-OMIT-TOP-DIAGNOSTIC'
    off,offlog=compose_locked(omitted,APP)
    layers=[Image.open(APP/v['source']).convert('RGBA') for v in recipe['layers']]
    prefix=Image.new('RGBA',(1254,1254));prefixes=[]
    for im in layers:prefix.alpha_composite(im);prefixes.append(prefix.copy())
    assert np.array_equal(np.asarray(off),np.asarray(prefixes[-2]))
    diff=np.any(np.asarray(control)!=np.asarray(off),axis=2);support=np.asarray(layers[-1])[:,:,3]>0
    assert not np.any(diff&~support)
    control.save(BASE/'composites/CONTROL.png');off.save(BASE/'composites/OMIT-TOP-DIAGNOSTIC.png')
    save(BASE/'composites/CONTROL.json',recipe);save(BASE/'composites/OMIT-TOP-DIAGNOSTIC.json',omitted)
    save(BASE/'checks/raster-reads.json',{'control':log,'ablation':offlog})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',22);box=tuple(contract['fixed_case']['window'])
    def board(path,items,columns):
        w,h=600,578;out=Image.new('RGBA',(w*columns,h*((len(items)+columns-1)//columns)),'#007f7f');d=ImageDraw.Draw(out)
        for i,(label,im) in enumerate(items):
            bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);x=(i%columns)*w;y=(i//columns)*h;out.alpha_composite(bg.crop(box).resize((600,528),Image.Resampling.NEAREST),(x,y+50));d.text((x+8,y+8),label,font=font,fill='white')
        out.save(BASE/'diagnostics'/path)
    board('control-omit-top-source6x.png',[('CONTROL：原六層',control),('只關閉頂層新甲／非修補候選',off),('頂層新甲單獨／原RGB與alpha',layers[-1]),('BODY層單獨／其餘層不顯示',layers[2])],2)
    board('all-six-source-planes6x.png',[(str(i+1)+' '+v['id'],im) for i,(v,im) in enumerate(zip(recipe['layers'],layers))],3)
    board('all-six-prefixes6x.png',[(str(i+1)+' 累加到 '+v['id'],im) for i,(v,im) in enumerate(zip(recipe['layers'],prefixes))],3)
    save(BASE/'checks/ablation.json',{'status':'PASS_SOURCE_INTEGRITY_ONLY','fixed_case':'NE/F03','source_layer_count':6,'control_parent_RGBA_difference':0,'omitted_layer':top['id'],'no_top_equals_exact_lower5_prefix':True,'outside_topalpha_support_RGBA_difference':0,'within_top_support_changed_RGBA_pixels':int(diff.sum()),'top_nonzeroalpha_pixels':int(support.sum()),'image_calls':0,'new_art_candidates':0,'composition_PNGs':2,'control_replays':1,'ablation_diagnostics':1,'source_plane_views':6,'prefix_views':6,'new_anatomy_or_style_pass':False,'owner_acceptance':'NOT_REVIEWED'})
    print('R045_ONE_ABLATION_PAIR_EXACT_NO_SOURCE_EDITS changed='+str(int(diff.sum())))

if __name__=='__main__':main()
