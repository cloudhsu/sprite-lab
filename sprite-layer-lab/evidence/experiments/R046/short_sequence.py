"""Register and export a NE-only common-neighbor contrast; do not reuse SE neighbors."""
import shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from register import BASE,APP,read,save,sha

def apng(path,frames,durations):
    assert not path.exists();frames[0].save(path,format='PNG',save_all=True,append_images=frames[1:],duration=durations,loop=1,disposal=0,blend=0)
    im=Image.open(path);assert im.n_frames==3 and im.info['loop']==1
    for i,f in enumerate(frames):im.seek(i);assert im.info['duration']==durations[i] and np.array_equal(np.asarray(im.convert('RGBA')),np.asarray(f.convert('RGBA')))
    return {'path':path.relative_to(BASE).as_posix(),'sha256':sha(path),'exact_decodes':3}

def main():
    cat=read(APP/'viewer/catalog.json');version=next(v for v in cat['versions'] if v['id']=='R016-V002');fixed=[];neighbors={}
    for key in ['F02','F04']:
        frame=next(f for f in version['directions']['NE']['frames'] if f['id']==key);p=(APP/'viewer'/frame['image']).resolve();neighbors[key]=p
        rp=(APP/'viewer'/frame['composition_record']).resolve();fixed.extend([{'path':p.relative_to(APP).as_posix(),'sha256':sha(p)},{'path':rp.relative_to(APP).as_posix(),'sha256':sha(rp)}])
    durations=[90,140,65];timeline=read(APP/'action-timeline.json');assert [next(f['duration_ms'] for f in timeline['frames'] if f['id']==k) for k in ['F02','F03','F04']]==durations
    save(BASE/'contracts/short-sequence-addendum.json',{'id':'R046-NE-THREE-EXPOSURE','status':'FROZEN_TRIAL','registered_before_exports':True,'base_contract_sha256':sha(BASE/'contracts/trial-v1.json'),'common_neighbors':fixed,'direction':'NE','middle_sources':[{'group':k,'path':'composites/'+k+'.png','sha256':sha(BASE/'composites'/(k+'.png'))} for k in ['A','D']],'durations_ms':durations,'mode':'once then hold F04; no wrap scored','new_art_candidates':0,'new_calls':0,'quality':'Mechanical and ordered-image review distinct from live1x perception; unchanged neighbors preserve their existing limits.'})
    (BASE/'sequences').mkdir();groups={};exports=[]
    for key in ['A','D']:
        paths=[neighbors['F02'],BASE/'composites'/(key+'.png'),neighbors['F04']];frames=[Image.open(p).convert('RGBA') for p in paths];groups[key]=frames
        for scale in [1254,512]:exports.append(apng(BASE/'previews'/(key+'-'+str(scale)+'-once.apng'),[im.resize((scale,scale),Image.Resampling.NEAREST) for im in frames],durations))
        save(BASE/'sequences'/(key+'.json'),{'id':'R046-'+key,'kind':'THREE_EXPOSURE_DIAGNOSTIC_NOT_FULL_ATTACK','canvas':[1254,1254],'pivot':read(BASE/'composites/D.json')['pivot'],'frames':[{'id':k,'source':p.relative_to(APP).as_posix(),'sha256':sha(p),'duration_ms':t} for k,p,t in zip(['F02','F03','F04'],paths,durations)],'playback_mode':'once','total_duration_ms':295,'new_image_calls':0,'new_eightframe_direction_animation':False,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        strip=Image.new('RGBA',(1536,1100),color);d=ImageDraw.Draw(strip)
        for j,key in enumerate(['A','D']):
            for i,phase in enumerate(['F02','F03','F04']):
                strip.alpha_composite(groups[key][i].resize((512,512),Image.Resampling.NEAREST),(i*512,j*550+35));d.text((i*512+8,j*550+7),key+' NE/'+phase+' '+str(durations[i])+'ms',font=font,fill='#223344' if name=='light' else 'white')
        strip.save(BASE/'previews'/('ordered-NE512-'+name+'.png'))
    save(BASE/'checks/short-sequence.json',{'status':'PASS_SOURCE_PIXEL_AND_TIMING_ONLY','diagnostic_sequences':2,'APNG_files':4,'exact_frame_decodes':12,'durations_ms':durations,'common_neighbors_same':True,'direction':'NE','full_attack_animations':0,'new_candidates':0,'live_motion_quality':'UNKNOWN','exports':exports})
    print('R046_NE_SHORT_SEQUENCE_2_PAIRS_4_APNG_12_EXACT_DECODES')

if __name__=='__main__':main()
