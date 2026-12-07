"""Recompose all64 from exact frozen recipes; diagnostics never retune the art."""
import copy,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,ROOT,DIRS,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def validate_inputs(trial,context_after=False):
    assert sha(BASE/'contracts/trial-v1.json')=='f614e366bf0ba8932fdce92dd62605dc20fe1df75bcfcc5a8915b03c0cd7e320'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_EXISTING_SOURCE_INTEGRATION'
    assert sha(BASE/'inputs/source-index.json')==trial['inputs_index_sha256']
    amendment=read(BASE/'contracts/AD001-ground-readside.json');assert amendment['parent_trial_sha256']==sha(BASE/'contracts/trial-v1.json')
    for row in trial['inputs']:
        if row['path']=='viewer/motion-reference.js':p=BASE/amendment['exact_old_copy']
        elif context_after and row['path'] in ['METHOD.md','action-catalog.json']:p=BASE/row['copy']
        else:p=APP/row['path']
        assert sha(p)==row['sha256'],row['path']
    followup=read(BASE/'contracts/AD002-ground-current-frame.json');assert followup['parent_AD001_sha256']==sha(BASE/'contracts/AD001-ground-readside.json')
    assert sha(BASE/followup['before_JS_copy'])==amendment['new_current_sha256']==followup['before_JS_sha256']
    latest=read(BASE/'contracts/AD004-current-without-base.json');assert latest['parent_AD002_sha256']==sha(BASE/'contracts/AD002-ground-current-frame.json')
    assert sha(BASE/latest['before_JS_copy'])==followup['new_current_JS_sha256']==latest['before_JS_sha256']
    assert sha(APP/amendment['new_current_path'])==latest['new_current_JS_sha256'] and sha(APP/'viewer/index.html')==latest['new_current_index_sha256'] and sha(APP/'viewer/app.js')==latest['new_current_app_sha256']

def view_tile(board,image,box,x,y,label,color,font):
    bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(image);crop=bg.crop(tuple(box));scale=min(360/crop.width,380/crop.height);crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST);board.alpha_composite(crop,(x+(360-crop.width)//2,y+50+(380-crop.height)//2));ImageDraw.Draw(board).text((x+5,y+8),label,font=font,fill='#223344' if color=='#eef2ef' else 'white')

def main():
    trial=read(BASE/'contracts/trial-v1.json');validate_inputs(trial);index=read(BASE/'inputs/source-index.json');font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18);durations=trial['playback']['durations_ms'];alloutputs=[];allreads=[];allseq=[];comparisons=[];animations=[];atlasrows=[]
    for group in ['CONTROL','INTEGRATED']:(BASE/'composites'/group).mkdir();(BASE/'sequences'/group).mkdir()
    colors=[('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]
    for direction in DIRS:
        rows=[v for v in index['frames'] if v['direction']==direction];images={g:[] for g in ['CONTROL','INTEGRATED']};sequence={g:[] for g in images}
        full=[Image.new('RGBA',(2048,1100),'#007f7f') for _ in range(2)];shoulders={name:[Image.new('RGBA',(1440,880),color) for _ in range(2)] for name,color in colors}
        for group in images:(BASE/'composites'/group/direction).mkdir()
        for i,row in enumerate(rows):
            key=row['id']
            for group in images:
                locked=row['groups'][group];recipe={'id':'R051-'+group+'-'+direction+'-'+key,'action':'atk01','direction':direction,'frame':key,'canvas':locked['canvas'],'pivot':locked['pivot'],'layers':copy.deepcopy(locked['layers']),'forbidden_guide_raster_sha256':locked['forbidden_guide_raster_sha256'],'world_displacement':'RUNTIME_OWNED_NOT_BAKED','motion_reference':copy.deepcopy(row['motion_reference']),'parent_recipe':locked['recipe'],'selected_expected_PNG':locked['image'],'selected_version':'R016-V002' if group=='CONTROL' else row['selected_version'],'selection_status':'ORIGINAL_CONTROL' if group=='CONTROL' else row['selection_status'],'diagnostic_only':True,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','derivation':'Exact source selection only. No source pixel,xy,order,mask edits in R051. Freshtransparent1254 canvas;previousderivedlayers preservedasfrozen.'}
                image,log=compose_locked(recipe,APP);a=np.asarray(image);expected=Image.open(APP/locked['image']).convert('RGBA');assert np.array_equal(a,np.asarray(expected)),(group,direction,key)
                output=BASE/'composites'/group/direction/(key+'.png')
                if i==7:assert np.array_equal(a,np.asarray(images[group][0]));shutil.copyfile(output.parent/'F01.png',output)
                else:image.save(output)
                assert sha(output)==locked['sha256'],('PNGserialization',group,direction,key)
                recipe['final_sha256']=sha(output);recipe['raster_reads']=log['raster_reads'];save(output.with_suffix('.json'),recipe);images[group].append(image)
                entry={'id':key,'phase':row['phase'],'duration_ms':row['duration_ms'],'source':output.relative_to(APP).as_posix(),'sha256':sha(output),'recipe':output.with_suffix('.json').relative_to(APP).as_posix()};sequence[group].append(entry);alloutputs.append({'group':group,'direction':direction,**entry});allreads.append({'group':group,'direction':direction,'frame':key,'reads':log})
            a=np.asarray(images['CONTROL'][-1]);b=np.asarray(images['INTEGRATED'][-1]);diff=np.any(a!=b,axis=2);changed=int(diff.sum());assert np.array_equal(a[850:,:,:],b[850:,:,:])
            if direction not in ['NE','NW']:assert not changed and sha(BASE/'composites/CONTROL'/direction/(key+'.png'))==sha(BASE/'composites/INTEGRATED'/direction/(key+'.png'))
            else:assert changed>0
            Image.fromarray(diff.astype('uint8')*255).save(BASE/'checks'/(direction+'-'+key+'-difference.png'))
            comparisons.append({'direction':direction,'frame':key,'selected_version':row['selected_version'],'selection_status':row['selection_status'],'control_layers':row['groups']['CONTROL']['layer_count'],'integrated_layers':row['groups']['INTEGRATED']['layer_count'],'RGBA_changes_vs_original':changed,'alpha_changes_vs_original':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'lowerbody_rows850_to1254_equal':True,'selected_source_RGBA_difference':0,'new_source_xy_or_order_edits':0,'pivot':row['motion_reference']['pivot'],'ground_y':row['motion_reference']['ground_y'],'world_displacement_owner':'RUNTIME'})
            for j,group in enumerate(images):
                board=full[i//4];x=(i%4)*512;y=j*550+35;board.alpha_composite(images[group][-1].resize((512,512),Image.Resampling.NEAREST),(x,y));draw=ImageDraw.Draw(board);draw.text((x+6,y-28),direction+'/'+key+' '+('原版' if group=='CONTROL' else ('肩甲政策' if direction in ['NE','NW'] else '原版保留'))+' '+str(row['duration_ms'])+'ms',font=font,fill='white');ground=y+row['motion_reference']['ground_y']*512/1254;draw.line((x,ground,x+511,ground),fill='#d68a37')
                for name,color in colors:view_tile(shoulders[name][i//4],images[group][-1],row['display_native_window'],(i%4)*360,j*440,direction+'/'+key+' '+('原版' if group=='CONTROL' else ('肩甲政策' if direction in ['NE','NW'] else '原版保留')),color,font)
        for group in images:
            assert len({v['sha256'] for v in sequence[group]})==7 and sequence[group][0]['sha256']==sequence[group][-1]['sha256']
            seq={'id':'R051-'+group+'-'+direction,'action':'atk01','direction':direction,'canvas':[1254,1254],'pivot':rows[0]['motion_reference']['pivot'],'frames':sequence[group],'playback_mode':'once','product_loop':False,'total_duration_ms':745,'logical_exposures':8,'unique_PNG_contents':7,'F08_byte_reuses_F01':True,'diagnostic_loop_note':'Separate loop export,180ms sameposeboundary; not productattackrepeat','selected_version':'R016-V002' if group=='CONTROL' else rows[0]['selected_version'],'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','new_image_calls':0};save(BASE/'sequences'/group/(direction+'.json'),seq);allseq.append({'group':group,'direction':direction,'path':(BASE/'sequences'/group/(direction+'.json')).relative_to(APP).as_posix(),'sha256':sha(BASE/'sequences'/group/(direction+'.json'))})
            small=[im.resize((512,512),Image.Resampling.NEAREST) for im in images[group]]
            for mode,plays in [('once',1),('diagnostic-loop',0)]:
                p=BASE/'previews'/(group+'-'+direction+'-512-'+mode+'.apng');small[0].save(p,format='PNG',save_all=True,append_images=small[1:],duration=durations,loop=plays,disposal=0,blend=0);ap=Image.open(p);assert ap.n_frames==8 and ap.info['loop']==plays
                for k,im in enumerate(small):ap.seek(k);assert ap.info['duration']==durations[k] and np.array_equal(np.asarray(ap.convert('RGBA')),np.asarray(im))
                animations.append({'group':group,'direction':direction,'mode':mode,'num_plays':plays,'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'decoded_equal_exposures':8,'durations_ms':durations,'total_ms':745})
        sheet=Image.new('RGBA',(5016,2508));tiles=[]
        for i,im in enumerate(images['INTEGRATED']):
            x=(i%4)*1254;y=(i//4)*1254;sheet.paste(im,(x,y));assert np.array_equal(np.asarray(sheet.crop((x,y,x+1254,y+1254))),np.asarray(im));tiles.append({'id':f'F{i+1:02}','xy':[x,y],'source_sha256':sequence['INTEGRATED'][i]['sha256']})
        p=BASE/'atlases'/(direction+'-native-4x2.png');sheet.save(p);atlasrows.append({'direction':direction,'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'size':[5016,2508],'tiles':tiles,'tile_RGBA_equal':8,'no_ground_or_labels_in_atlas':True})
        for i,board in enumerate(full):board.save(BASE/'previews'/(direction+'-wholebody512'+('-F01-F04.png' if i==0 else '-F05-F08.png')))
        for name,boards in shoulders.items():
            for i,board in enumerate(boards):board.save(BASE/'previews'/(direction+'-shoulders-'+name+('-F01-F04.png' if i==0 else '-F05-F08.png')))
        stage={'action':'atk01','direction':direction,'canvas':[1254,1254],'pivot':rows[0]['motion_reference']['pivot'],'frames':[{'id':v['id'],'image':v['source'],'sha256':v['sha256'],'duration_ms':v['duration_ms']} for v in sequence['INTEGRATED']],'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in sequence['INTEGRATED']],'scope':'Full8exposure diagnosticbundle, sixdirectionsretained, notowneracceptedclip'};save(BASE/'checks'/('stage-manifest-'+direction+'.json'),stage)
    for phase in range(1,9):
        board=Image.new('RGBA',(2048,1100),'#007f7f');draw=ImageDraw.Draw(board)
        for i,d in enumerate(DIRS):
            im=Image.open(BASE/'composites/INTEGRATED'/d/f'F{phase:02}.png').convert('RGBA');x=(i%4)*512;y=(i//4)*550+35;board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST),(x,y));draw.text((x+6,y-28),d+f'/F{phase:02} '+('肩甲政策' if d in ['NE','NW'] else '原版保留'),font=font,fill='white');ground=y+index['pivot'][1]*512/1254;draw.line((x,ground,x+511,ground),fill='#d68a37')
        board.save(BASE/'previews'/f'eight-directions-F{phase:02}.png')
    unique={g:len({v['sha256'] for v in alloutputs if v['group']==g}) for g in ['CONTROL','INTEGRATED']};assert unique=={'CONTROL':56,'INTEGRATED':56};assert len({v['sha256'] for v in alloutputs})==70
    assert sum(v['control_layers'] for v in comparisons)==327 and sum(v['integrated_layers'] for v in comparisons)==312
    save(BASE/'checks/composition.json',{'status':'PASS_ALL128_EXACT_FROZEN_SOURCE_REPLAYS','direction_count':8,'exposures_per_group':64,'unique_contents_per_group':unique,'unique_contents_union':70,'PNG_composition_exports':128,'changed_exposures':sum(v['RGBA_changes_vs_original']>0 for v in comparisons),'retained_exposures':sum(v['RGBA_changes_vs_original']==0 for v in comparisons),'layer_placements':{'CONTROL':327,'INTEGRATED':312},'source_RGBA_value_edits':0,'new_source_raster_layers':0,'guide_RGBA_reads':0,'new_art_frame_candidates':0,'integration_bundles':1,'rows':comparisons,'outputs':alloutputs,'role_guard_limit':'Cannot detectproxyshapes alreadybakedinsideAIart; zero directguidereads notanatomycertification'})
    save(BASE/'checks/raster-reads.json',{'reads':allreads});save(BASE/'checks/animation-export.json',{'status':'PASS_ALL32_APNG_EXACT_DECODE_MODES_AND_TIMING','files':32,'unique_contents':len({v['sha256'] for v in animations}),'decoded_equal_exposures':256,'exports':animations,'main_mode':'once_afterF08stop','diagnostic_loop_separate':True,'live1x':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED'}});save(BASE/'checks/atlases.json',{'status':'PASS_8_NATIVE_ATLASES_64_EXACT_TILES','files':8,'tiles_equal':64,'atlases':atlasrows});save(BASE/'sequences/bundle.json',{'id':'R051-EIGHT-DIRECTION-DIAGNOSTIC','sequences':allseq,'art_selection_changes_directions':['NE','NW'],'unchanged_directions':['N','E','SE','S','SW','W'],'owner_review':{'status':'NOT_REVIEWED'}})
    print(__import__('json').dumps({'status':'R051_ALL8_EXPORTED','PNG':128,'unique_union':70,'APNG':32,'decoded_exposures':256,'atlases':8,'layer_placements':[327,312]}))

if __name__=='__main__':main()
