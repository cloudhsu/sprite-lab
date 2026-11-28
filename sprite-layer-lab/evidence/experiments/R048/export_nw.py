"""Conditional NW direction policy; requires source preflight, never repairs pixels."""
import shutil
import numpy as np
from PIL import Image,ImageDraw
from prepare import BASE,APP,read,save,sha
from diagnose import pinned,fresh,export,tile,plane,FONT
from source_policy import omit_named_cap

def main():
    index=pinned();review=read(BASE/'reviews/astra-nw-preflight.json')
    assert review['status']=='APPROVED_ONE_NW_EIGHT_PHASE_SOURCE_POLICY'
    assert review['trial_sha256']==sha(BASE/'contracts/trial-v1.json')
    cases=[v for v in index['topology_frames'] if v['direction']=='NW'];assert len(cases)==8
    ims={g:[] for g in ['CONTROL','SINGLE-SOURCE']};seq={g:[] for g in ims};rows=[];logs=[]
    boards={name:[Image.new('RGBA',(1440,800),color) for _ in range(2)] for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]}
    full=[Image.new('RGBA',(2048,1100),'#007f7f') for _ in range(2)]
    for g in ims:(BASE/'composites'/('NW-'+g)).mkdir()
    for i,case in enumerate(cases):
        key=case['id'];parent=read(APP/case['recipe']);off,removed=omit_named_cap(parent);assert removed
        for g,r in [('CONTROL',parent),('SINGLE-SOURCE',off)]:
            output=BASE/'composites'/('NW-'+g)/(key+'.png');recipe=fresh(parent,r['layers'],'NW-'+g+'-'+key)
            image,log=export(output,recipe)
            if i==7:
                assert np.array_equal(np.asarray(image),np.asarray(ims[g][0]))
                # Explicit byte reuse while retaining this exposure's own source log.
                shutil.copyfile(output.parent/'F01.png',output)
                assert sha(output)==recipe['final_sha256']
            ims[g].append(image);seq[g].append({'id':key,'phase':case['phase'],'duration_ms':case['duration_ms'],'source':output.relative_to(APP).as_posix(),'sha256':sha(output),'recipe':output.with_suffix('.json').relative_to(APP).as_posix()});logs.append({'group':g,'frame':key,'reads':log})
        a=np.asarray(ims['CONTROL'][-1]);b=np.asarray(ims['SINGLE-SOURCE'][-1]);support=np.asarray(plane(removed))[:,:,3]>0;diff=np.any(a!=b,axis=2);assert not np.any(diff&~support)
        assert np.array_equal(a,np.asarray(Image.open(APP/case['image']).convert('RGBA')))
        assert np.array_equal(a[850:,:,:],b[850:,:,:])
        retreat=(a[:,:,3]>=192)&(b[:,:,3]<=16)
        for name,mask in [('difference',diff),('support',support),('alpha-retreat',retreat)]:Image.fromarray(mask.astype('uint8')*255).save(BASE/'checks'/('NW-'+key+'-'+name+'.png'))
        rows.append({'id':key,'control_layers':len(parent['layers']),'candidate_layers':len(off['layers']),'RGBA_changes':int(diff.sum()),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'high192_to_low16_flags':int(retreat.sum()),'outside_top_support_RGBA_changes':0,'source_RGBA_edits':0,'placement_edits':0,'lowerbody_rows850_to1254_RGBA_equal':True,'pivot':parent['pivot']})
        for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
            for j,g in enumerate(ims):tile(boards[name][i//4],ims[g][-1],case['display_native_window'],(i%4)*360,j*400,key+' '+g,color)
        for j,g in enumerate(ims):
            x=(i%4)*512;y=j*550+35;board=full[i//4];board.alpha_composite(ims[g][-1].resize((512,512),Image.Resampling.NEAREST),(x,y));draw=ImageDraw.Draw(board);draw.text((x+5,y-28),key+' '+g+' '+str(case['duration_ms'])+'ms',font=FONT,fill='white');ground=y+parent['pivot'][1]*512/1254;draw.line((x,ground,x+511,ground),fill='#d68a37')
    durations=[v['duration_ms'] for v in cases];assert sum(durations)==745;animations=[]
    for g in ims:
        assert len({v['sha256'] for v in seq[g]})==7
        save(BASE/'sequences'/('NW-'+g+'.json'),{'id':'R048-NW-'+g,'action':'atk01','direction':'NW','canvas':[1254,1254],'pivot':cases[0]['pivot'],'frames':seq[g],'playback_mode':'loop','total_duration_ms':745,'logical_exposures':8,'unique_PNG_contents':7,'F08_byte_reuses_F01':True,'F08_F01_samepose_configured_ms':180,'source_policy':'Only named newcap omitted, all other sourcebytes/xy/order unchanged' if g!='CONTROL' else 'Original replay','production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED'})
        for scale in [1254,512]:
            frames=[im.resize((scale,scale),Image.Resampling.NEAREST) for im in ims[g]];p=BASE/'previews'/('NW-'+g+'-'+str(scale)+'-loop.apng');assert not p.exists()
            frames[0].save(p,format='PNG',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=0,blend=0)
            ap=Image.open(p);assert ap.n_frames==8 and ap.info['loop']==0
            for i,image in enumerate(frames):ap.seek(i);assert ap.info['duration']==durations[i] and np.array_equal(np.asarray(ap.convert('RGBA')),np.asarray(image))
            animations.append({'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'decoded_equal_exposures':8,'durations_ms':durations,'total_ms':745})
    for name,group in boards.items():
        for i,board in enumerate(group):board.save(BASE/'previews'/('NW-shoulders-'+name+('-F01-F04.png' if i==0 else '-F05-F08.png')))
    for i,board in enumerate(full):board.save(BASE/'previews'/('NW-wholebody-512'+('-F01-F04.png' if i==0 else '-F05-F08.png')))
    save(BASE/'checks/nw-composition.json',{'status':'PASS_EXACT_REPLAY_AND_SOURCE_SUPPORT_ONLY','direction_policy_candidates':1,'control_exposures':8,'candidate_exposures':8,'unique_frame_contents_per_group':7,'PNG_exports':16,'control_layer_placements':sum(v['control_layers'] for v in rows),'candidate_layer_placements':sum(v['candidate_layers'] for v in rows),'image_calls':0,'new_source_rasters':0,'rows':rows})
    save(BASE/'checks/nw-raster-reads.json',{'exposures':logs})
    save(BASE/'checks/nw-animation.json',{'status':'PASS_EXACT_DECODE_AND_CONFIGURED_TIMING','APNG_files':4,'decoded_equal_exposures':32,'exports':animations,'live1x_subjective_motion':'UNKNOWN','owner_acceptance':'NOT_REVIEWED'})
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print('R048_ONE_NW8_SOURCE_POLICY_EXPORTED_44_TO36_PLACEMENTS')

if __name__=='__main__':main()
