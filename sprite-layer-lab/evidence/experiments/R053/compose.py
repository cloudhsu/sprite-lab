"""One prelocked continuous-parent band via actual transparent layer composition."""
import copy,sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked
def main():
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_LOCKED_SLEEVE_BAND_CANDIDATE';trial=read(BASE/'contracts/trial-v1.json');index=read(BASE/'inputs/source-index.json');assert sha(BASE/'inputs/source-index.json')==trial['input_index_sha256']
    for row in index['files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    for name,key in [('contracts/mask-rule-v1.json','mask_rule_sha256'),('masks/sleeve-interior-band1254.png','mask_sha256'),('masks/coordinates.json','mask_coordinate_sha256')]:assert sha(BASE/name)==trial[key]
    mask=np.asarray(Image.open(BASE/'masks/sleeve-interior-band1254.png'))>0;assert int(mask.sum())==trial['mask_pixels']==65;coords=read(BASE/'masks/coordinates.json');recipe=read(APP/index['baseline_recipe']);complete=np.asarray(Image.open(APP/index['complete_RIGHT']).convert('RGBA'));baseline=Image.open(APP/index['baseline_PNG']).convert('RGBA');a=np.asarray(baseline);patch=np.zeros_like(complete);patch[mask]=complete[mask];patchfile=BASE/'layers/RIGHT-complete-sleeve-band1254.png';Image.fromarray(patch).save(patchfile)
    derived=[];candidate=copy.deepcopy(recipe);layers=[];carriers={'ORIGINAL-outside-repair','RIGHT-back','RIGHT-front'};partproof=[]
    for layer in recipe['layers']:
        row=copy.deepcopy(layer)
        if layer['id'] in carriers:
            original=np.asarray(Image.open(APP/layer['source']).convert('RGBA'));cleared=original.copy();removed=np.zeros_like(original);removed[mask]=original[mask];cleared[mask]=0;assert np.array_equal(cleared.astype('uint16')+removed.astype('uint16'),original.astype('uint16'));dest=BASE/'layers'/(layer['id']+'-band-cleared1254.png');Image.fromarray(cleared).save(dest);row.update(source=dest.relative_to(APP).as_posix(),sha256=sha(dest),role='FORMAL_AI_PATCH',derivation='Existing original carrier cleared only at frozen65pointmask; original fullsource preserved');derived.append(dest);partproof.append({'id':layer['id'],'changed_pixels':int(np.any(cleared!=original,axis=2).sum()),'outside_mask_changes':int(np.any(cleared!=original,axis=2)[~mask].sum()),'uint16_partition_restores_original':True,'source_original':layer['source'],'source_original_sha256':layer['sha256'],'derived':row['source'],'derived_sha256':row['sha256']})
        if layer['id']=='NEW-PAULDRON-above-sleeve':layers.append({'id':'RIGHT-native-continuous-sleeve-band','role':'FORMAL_AI_PATCH','source':patchfile.relative_to(APP).as_posix(),'sha256':sha(patchfile),'paste_xy':[0,0],'derivation':'Samecoordinate65existing fullRIGHT RGBA, deterministic extraction; not new generated source'})
        layers.append(row)
    assert len(derived)==3 and len(layers)==7;candidate.update(id='R053-CANDIDATE-S-F02',layers=layers,diagnostic_only=True,production_composite_allowed=False,derivation='One locked65point nativecontinuoussleeveRGBA substitution; originalcompleteRIGHT preserved; freshtransparentcanvas, no finalpixel overwrite')
    images={};outputs=[]
    for group,r in [('CONTROL',copy.deepcopy(recipe)),('CANDIDATE',candidate)]:
        r.update(id='R053-'+group+'-S-F02',owner_acceptance='NOT_REVIEWED',diagnostic_only=True,production_composite_allowed=False);image,log=compose_locked(r,APP);dest=BASE/'composites'/(group+'.png');assert not dest.exists();image.save(dest);r.update(final_sha256=sha(dest),raster_reads=log['raster_reads']);save(dest.with_suffix('.json'),r);save(BASE/'checks'/(group+'-readlog.json'),log);images[group]=image;outputs.append({'group':group,'path':dest.relative_to(BASE).as_posix(),'sha256':sha(dest),'layers':len(r['layers'])})
    assert sha(BASE/'composites/CONTROL.png')==sha(APP/index['baseline_PNG']);b=np.asarray(images['CANDIDATE']);diff=np.any(a!=b,axis=2);assert np.array_equal(b[mask],complete[mask]) and not diff[~mask].any() and int(diff.sum())==65
    for x,y in coords['protected']:assert np.array_equal(b[y,x],a[y,x])
    unchanged=[v for v in candidate['layers'] if v['id'] not in carriers and v['id']!='RIGHT-native-continuous-sleeve-band'];assert len(unchanged)==3
    for v in unchanged:assert v==next(x for x in recipe['layers'] if x['id']==v['id'])
    Image.fromarray(diff.astype('uint8')*255).save(BASE/'checks/actual-RGBA-diff-mask.png');samples=[]
    for xy in [[520,592],[525,590],[530,587],[535,585],[540,582]]:
        x,y=xy;samples.append({'xy':xy,'inside_mask':bool(mask[y,x]),'CONTROL':a[y,x].tolist(),'CANDIDATE':b[y,x].tolist(),'complete_RIGHT':complete[y,x].tolist()})
    save(BASE/'checks/composition.json',{'status':'PASS_LOCKED65POINT_SOURCE_SUBSTITUTION','outputs':outputs,'mask_pixels':65,'changed_RGBA_pixels':65,'mask_outside_RGBA_changes':0,'candidate_inside_equals_complete_parent':True,'source_carrier_partitions':partproof,'unchanged_original_layers':[v['id'] for v in unchanged],'protected_points_unchanged':coords['protected'],'line_samples':samples,'candidate_alpha_delta_min':int((b[:,:,3].astype('int16')-a[:,:,3].astype('int16'))[mask].min()),'candidate_alpha_delta_max':int((b[:,:,3].astype('int16')-a[:,:,3].astype('int16'))[mask].max()),'fresh_canvas_export':True,'postexport_pixel_fixes':0,'full_RIGHT_parent_preserved':{'path':index['complete_RIGHT'],'sha256':sha(APP/index['complete_RIGHT'])},'image_calls':0,'art_candidates':1,'owner_review':'NOT_REVIEWED'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19);box=(495,540,620,630)
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        board=Image.new('RGBA',(1000,410),color);draw=ImageDraw.Draw(board)
        for i,group in enumerate(['CONTROL','CANDIDATE']):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[group]);board.alpha_composite(bg.crop(box).resize((500,360),Image.Resampling.NEAREST),(i*500,45));draw.text((i*500+5,7),'原版／65點不改' if group=='CONTROL' else '65點完整袖面／尖角保留',font=font,fill='#223344' if name=='light' else 'white')
        board.save(BASE/'previews'/('sleeve-band4x-'+name+'.png'))
    whole=Image.new('RGBA',(1024,560),'#007f7f');draw=ImageDraw.Draw(whole)
    for i,group in enumerate(['CONTROL','CANDIDATE']):
        bg=Image.new('RGBA',(1254,1254),'#007f7f');bg.alpha_composite(images[group]);whole.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(i*512,40));draw.text((i*512+8,8),'原版' if group=='CONTROL' else '65點袖內帶候選／作者尚未驗收',font=font,fill='white')
    y=40+round(959.7679596858778/1254*512);draw.line((0,y,1023,y),fill='#9dccbb',width=1);whole.save(BASE/'previews/wholebody512.png')
    neighbors={key:Image.open(APP/('evidence/experiments/R051/composites/INTEGRATED/S/'+key+'.png')).convert('RGBA') for key in ['F01','F03']};durations=[90,90,140];timeline=read(BASE/'inputs/timeline-used.json');assert [v['duration_ms'] for v in timeline['frames'][:3]]==durations;animationrows=[];board=Image.new('RGBA',(1536,1100),'#007f7f');draw=ImageDraw.Draw(board)
    for gi,group in enumerate(['CONTROL','CANDIDATE']):
        ims=[neighbors['F01'],images[group],neighbors['F03']];frames=[]
        for i,(key,im,duration) in enumerate(zip(['F01','F02','F03'],ims,durations)):
            source=(BASE/'composites'/(group+'.png')) if key=='F02' else APP/('evidence/experiments/R051/composites/INTEGRATED/S/'+key+'.png');frames.append({'id':key,'duration_ms':duration,'image':source.relative_to(APP).as_posix(),'sha256':sha(source)});bg=Image.new('RGBA',(1254,1254),'#007f7f');bg.alpha_composite(im);board.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(i*512,gi*550+35));draw.text((i*512+6,gi*550+6),group+' '+key+' / '+str(duration)+'ms',font=font,fill='white')
        save(BASE/'sequences'/(group+'.json'),{'id':'R053-'+group,'action':'atk01','direction':'S','diagnostic_scope':'FIRST3PHASES_ONLY_NOT_COMPLETE_ATTACK','frames':frames,'total_ms':320,'changed_frame':'F02' if group=='CANDIDATE' else None,'owner_review':'NOT_REVIEWED'});small=[im.resize((512,512),Image.Resampling.NEAREST) for im in ims]
        for mode,plays in [('once',1),('diagnostic-loop',0)]:
            dest=BASE/'previews'/(group+'-3phase-'+mode+'.apng');small[0].save(dest,format='PNG',save_all=True,append_images=small[1:],duration=durations,loop=plays,disposal=0,blend=0);decoded=Image.open(dest);assert decoded.n_frames==3 and decoded.info['loop']==plays
            for i in range(3):decoded.seek(i);assert int(decoded.info['duration'])==durations[i] and np.array_equal(np.asarray(decoded.convert('RGBA')),np.asarray(small[i]))
            animationrows.append({'path':dest.relative_to(BASE).as_posix(),'sha256':sha(dest),'frames':3,'num_plays':plays,'durations_ms':durations,'decoded_exposures_equal':3})
    board.save(BASE/'previews/three-phases512.png');save(BASE/'checks/animation-export.json',{'status':'PASS_FOUR3FRAME_APNG12_EXPOSURES','packages':animationrows,'scope':'First3phases diagnostic, notfullattack; loopjumpF03toF01notproductcycle','total_ms':320,'new_art_candidates':1})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R053/'
    for event_id,stage,verdict,operation,outputs in [('R053-S01-DESIGN','design','PASS','預鎖65點與單一候選，不碰尖角／混端',[prefix+'contracts/trial-v1.json',prefix+'masks/coordinates.json']),('R053-S02-GENERATE-NA','generate','NOT_APPLICABLE','0模型呼叫，沿既有完整RIGHT同座標RGBA',[prefix+'inputs/hold-before.json']),('R053-S03-REGISTER','register','PASS','三舊承載層只清mask，完整袖面另層置甲前',[prefix+'checks/composition.json']),('R053-S04-COMPOSE','compose','PASS','新透明畫布標準合成，65點內等完整父，外0差',[prefix+'composites/CANDIDATE.png',prefix+'composites/CANDIDATE.json',prefix+'checks/composition.json'])]:
        record_event(APP,{'event_id':event_id,'round_id':'R053','actor':'root','action':'atk01','direction':'S','frame':'F02','stage':stage,'execution':'DONE','verdict':verdict,'operation':operation,'reason':'單因素完整袖面內帶；程式一致不當美術接受','inputs':[prefix+'inputs/source-index.json'],'outputs':outputs,'checks':[],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    print(json.dumps({'status':'R053_ONE_CANDIDATE_COMPOSED','changed_points':65,'outside_changes':0,'derived_carriers':3,'source_patch_layers':1,'line_samples':samples,'APNG_packages':4,'decoded_exposures':12}))
if __name__=='__main__':main()
