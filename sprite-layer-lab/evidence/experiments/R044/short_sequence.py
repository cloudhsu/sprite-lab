"""Append a separately registered timing diagnostic using the same one candidate."""
import copy,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha

def export(path,frames,durations):
    assert not path.exists()
    frames[0].save(path,format='PNG',save_all=True,append_images=frames[1:],duration=durations,loop=1,disposal=0,blend=0)
    im=Image.open(path);assert im.n_frames==3 and im.info['loop']==1
    for i,f in enumerate(frames):
        im.seek(i);assert im.info['duration']==durations[i] and np.array_equal(np.asarray(im.convert('RGBA')),np.asarray(f.convert('RGBA')))
    return {'path':path.relative_to(BASE).as_posix(),'sha256':sha(path),'exact_decodes':3,'duration_ms':durations,'loop':1}

def main():
    assert read(BASE/'reviews/astra-art.json')['status']=='LOCAL_IMPROVEMENT_WITH_LIMITS'
    rows=[]
    for f in ['F02','F04']:
        for ext in ['png','json']:
            src=APP/'evidence/experiments/R038/inputs'/(f+'-common.'+ext);dest=BASE/'inputs'/src.name
            assert not dest.exists();shutil.copyfile(src,dest);rows.append({'source':src.relative_to(APP).as_posix(),'copy':dest.relative_to(BASE).as_posix(),'sha256':sha(src)})
    p=APP/'action-timeline.json';shutil.copyfile(p,BASE/'inputs/timeline-used.json');rows.append({'source':'action-timeline.json','copy':'inputs/timeline-used.json','sha256':sha(p)})
    old=read(BASE/'inputs/PARENT-recipe.json');durations=[90,140,65]
    timeline=read(BASE/'inputs/timeline-used.json');assert [next(v['duration_ms'] for v in timeline['frames'] if v['id']==f) for f in ['F02','F03','F04']]==durations
    contract={'id':'R044-ADDITIONAL-THREE-EXPOSURE-DIAGNOSTIC','status':'FROZEN_TRIAL','registered_before_sequence_export':True,'base_trial_sha256':sha(BASE/'contracts/trial-v1.json'),'candidate_count_unchanged':1,'reason':'Astra local review suggests temporal check; no second RGB edit.','common_neighbors':rows,'middle':['composites/CONTROL.png','composites/RGB-B.png'],'middle_sha256':[sha(BASE/'composites/CONTROL.png'),sha(BASE/'composites/RGB-B.png')],'durations_ms':durations,'mode':'once then holdF04; no wrap scored','mechanical_criteria':['Neighbors samebytes','Only F03 differs,99RGB;allalpha unchanged','Originalcanvas1254/pivot no local reposition','APNG threeframe RGBA and timing exact'],'art_motion':'Record separately; ordered still strips do not establish live perceptual flicker acceptance','new_calls':0,'new_sources':0,'new_candidates':0,'full_eightframe_attack':False,'owner_acceptance':'NOT_REVIEWED'}
    save(BASE/'contracts/short-sequence-addendum.json',contract)
    (BASE/'sequences').mkdir()
    framegroups={};exports=[]
    for group in ['CONTROL','RGB-B']:
        paths=[BASE/'inputs/F02-common.png',BASE/'composites'/(group+'.png'),BASE/'inputs/F04-common.png']
        ims=[Image.open(p).convert('RGBA') for p in paths];framegroups[group]=ims
        for scale in [1254,512]:exports.append(export(BASE/'previews'/(group+'-'+str(scale)+'-once.apng'),[im.resize((scale,scale),Image.Resampling.NEAREST) for im in ims],durations))
        save(BASE/'sequences'/(group+'.json'),{'id':'R044-'+group,'kind':'THREE_EXPOSURE_DIAGNOSTIC_NOT_FULL_ATTACK','canvas':[1254,1254],'pivot':old['pivot'],'frames':[{'id':f,'source':p.relative_to(APP).as_posix(),'sha256':sha(p),'duration_ms':t} for f,p,t in zip(['F02','F03','F04'],paths,durations)],'playback_mode':'once','total_duration_ms':295,'end':'HoldF04; F04→F02 wrap not scored','new_image_calls':0,'new_eightframe_direction_animation':False,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        paired=[];strip=Image.new('RGBA',(1536,1100),color)
        for i,frame in enumerate(['F02','F03','F04']):
            board=Image.new('RGBA',(1040,560),color)
            for j,group in enumerate(['CONTROL','RGB-B']):
                tile=framegroups[group][i].resize((512,512),Image.Resampling.NEAREST);board.alpha_composite(tile,(j*520,35));strip.alpha_composite(tile,(i*512,j*550+35))
                y=35+old['pivot'][1]*512/1254
                ImageDraw.Draw(board).line((j*520,y,j*520+511,y),fill='#d68a37')
                ImageDraw.Draw(strip).line((i*512,j*550+y,i*512+511,j*550+y),fill='#d68a37')
                for image,xy in [(board,(j*520+8,7)),(strip,(i*512+8,j*550+7))]:ImageDraw.Draw(image).text(xy,group+' '+frame+' '+str(durations[i])+'ms',font=font,fill='#223344' if name=='light' else 'white')
            paired.append(board)
        exports.append(export(BASE/'previews'/('paired-'+name+'-once.apng'),paired,durations));strip.save(BASE/'previews'/('ordered-512-'+name+'.png'))
    for i in [0,2]:assert np.array_equal(np.asarray(framegroups['CONTROL'][i]),np.asarray(framegroups['RGB-B'][i]))
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/short-sequence.json',{'status':'PASS_TIMING_AND_PIXEL_INTEGRITY_ONLY','exports':exports,'APNG_files':7,'exact_frame_decodes':21,'diagnostic_sequences':2,'new_candidate_count':0,'durations_ms':durations,'common_neighbors_equal':True,'middle_RGB_changed':99,'alpha_changes':0,'mode':'once','runtime_art_flicker':'UNKNOWN_PENDING_LIVE_REVIEW','full_attack_animations':0,'owner_acceptance':'NOT_REVIEWED'})
    print('R044_2_DIAGNOSTIC_SEQUENCES_7_APNG_21_EXACT_DECODES')

if __name__=='__main__':main()
