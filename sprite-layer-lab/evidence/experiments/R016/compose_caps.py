"""Independent AI steel cap above sleeve, AI socket below sleeve; source replay."""
from pathlib import Path
import argparse,copy,hashlib,json,importlib.util,sys,shutil
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from scipy.ndimage import label,distance_transform_edt
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
from resolve_image_source import resolve_image_source
from record_workflow_step import record_event
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'));rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def event(d,key,version,stage,outputs,operation,checks):
 record_event(p,{'event_id':f'R016-{version}-{stage}-{key}','round_id':'R016','actor':'root','action':'atk01','direction':d,'frame':key,'stage':stage,'execution':'DONE','verdict':'REVIEW','run_label':'R016／獨立肩甲 '+d,'operation':operation,'reason':'肩甲新前景層覆袖根；使用者接受與機械重播分開。','inputs':[rel(r/'contracts/production-v1.json'),rel(r/'feedback.json')],'outputs':[rel(f) for f in outputs],'checks':checks,'owner_review':{'status':'NOT_REVIEWED','source':None}})
def plate_mask(a,expected):
 rgb=a[:,:,:3].astype('int16');yy,xx=np.mgrid[:512,:512];region=(abs(xx-expected[0])<48)&(abs(yy-expected[1])<48);seed=region&(a[:,:,3]>=100)&(rgb.mean(2)>95)&(np.ptp(rgb,axis=2)<65);labels,n=label(seed,np.ones((3,3)));candidates=[]
 for num in range(1,n+1):
  y,x=np.where(labels==num)
  if len(x)<12:continue
  center=np.array([x.mean(),y.mean()]);candidates.append((np.linalg.norm(center-expected)-min(len(x),250)/25,num))
 if not candidates:raise ValueError('No finished gray cap source component')
 core=labels==min(candidates)[1];mask=np.array(Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0;mask&=a[:,:,3]>0;return mask,core
def main(d,version):
 contract=read(r/'contracts/production-v1.json');layout=read(r/f'contracts/layout-{d}.json');selectionfile=r/'contracts/source-selection-v2.json' if (r/'contracts/source-selection-v2.json').exists() else r/'contracts/source-selection-v1.json';selection=read(selectionfile).get(d,{}) if selectionfile.exists() else {};job=r/'attempts'/selection.get('attempt',f'R016-{d}-PAULDRON-A01');source,provenance=resolve_image_source(job);raw=Image.open(job/'raw.png').convert('RGBA');w,h=raw.size;assert w%4==0 and h%2==0 and w/4/(h/2)==.75,(raw.size,'fixed384x512gridaspect');cw,ch=w//4,h//2
 base=r/f'formal-layers/{version}';dest=r/f'composites/{version}';base.mkdir(parents=True,exist_ok=False);dest.mkdir(parents=True,exist_ok=False);shutil.copyfile(Path(__file__),base/'compose_caps.snapshot.py')
 helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_pixels.py');spec=importlib.util.spec_from_file_location('shared_pixels',helper);pixels=importlib.util.module_from_spec(spec);spec.loader.exec_module(pixels);original=np.array(raw);a=pixels.key_magenta(original.copy(),90,160);a[a[:,:,3]==0]=0;Image.fromarray(a).save(base/'dekeyed-atlas.png');Image.fromarray((np.any(a!=original,axis=2)*255).astype('uint8')).save(base/'removed-context-mask.png');results=[];font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',17)
 for i,row in enumerate(layout['frames']):
  key=row['frame'];folder=base/key;folder.mkdir();inputfolder=r/f'inputs/{d}/{key}';box=[(i%4)*cw,(i//4)*ch,(i%4+1)*cw,(i//4+1)*ch];tile=Image.fromarray(a).crop(box).resize((96,128),Image.Resampling.LANCZOS);assembly=Image.new('RGBA',(512,512));x0,y0,x1,y1=row['crop_native512'];assembly.alpha_composite(tile,(x0,y0));aa=np.array(assembly)
  support=np.array(Image.fromarray(((aa[:,:,3]>=180)*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)))>0;haze=(aa[:,:,3]<64)&~support;aa[haze]=0;assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png')
  if selection.get('ink_isolation'):
   from isolate_ink_source import isolate,place
   before=aa.copy();isolated,kept,measured=isolate(aa,row['shoulder_expected_native512']);target=np.array(Image.open(inputfolder/'guide-cap-mask512.png'))>0;aa,proof=place(isolated,measured,target,selection['uniform_component_scale']);Image.fromarray(before).save(folder/'PAULDRON-before-white-shadow-isolation512.png');Image.fromarray(isolated).save(folder/'PAULDRON-isolated-ink512.png');Image.fromarray((kept*255).astype('uint8')).save(folder/'source-ink-isolation-mask512.png');put(folder/'whole-component-source-scale.json',proof);assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png')
  registration=read(r/'contracts/component-registration-v1.json').get(d) if selection.get('rigid_registration',True) else None
  if registration:
   from register_cap_source import register
   before=aa.copy();target=np.array(Image.open(inputfolder/'guide-cap-mask512.png'))>0;aa,kept,proof=register(aa,target);Image.fromarray(before).save(folder/'PAULDRON-and-socket-before-rigid-registration512.png');Image.fromarray((kept*255).astype('uint8')).save(folder/'source-component-isolation-mask512.png');put(folder/'whole-component-registration.json',proof);assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png')
  chromarule=read(r/'contracts/chroma-repair-v1.json').get(d,{}).get(key)
  if chromarule:
   from source_edge_rejoin import rejoin
   cleaned,changed,proof=rejoin(aa);bx0,by0,bx1,by1=chromarule['box_native512'];allowed=np.zeros((512,512),bool);allowed[by0:by1,bx0:bx1]=True;actual=changed&allowed;aa[actual,:3]=cleaned[actual,:3]
   proof['mappings']=[v for v in proof['mappings'] if allowed[v['destination_xy'][1],v['destination_xy'][0]]];proof.update({'modified_pixels':int(actual.sum()),'scope_box':chromarule['box_native512'],'alpha_unchanged':True,'unresolved_xy_in_scope':[v for v in proof['unresolved_xy'] if allowed[v[1],v[0]]]});assembly.save(folder/'PAULDRON-and-socket-before-RGB-clean512.png');put(folder/'source-RGB-repair.json',proof);assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png')
  farvisible=None
  if d=='NW':
   from far_cap_aperture import aperture
   from register_cap_source import register
   faractual=np.array(Image.open(p/row['baseline_image']).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS));farrule=read(r/'contracts/NW-actual-far-cap-v1.json')['frames'][key];farcore,farvisible=aperture(faractual,farrule);before=aa.copy();aa,kept,proof=register(aa,farcore);Image.fromarray(before).save(folder/'PAULDRON-before-actual-far-shoulder-registration512.png');Image.fromarray((farvisible*255).astype('uint8')).save(folder/'actual-far-cap-visible-aperture512.png');put(folder/'actual-far-shoulder-registration.json',{**proof,'observed_actual_seed_and_roi':farrule,'old_cap_retained_under_new':True,'full_source_hidden_by_original_body_outside_aperture':True});assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png')
  metal,core=plate_mask(aa,np.array(row['shoulder_expected_native512']));protect=np.array(Image.open(inputfolder/'protected-head-mask512.png'))>0;oldmask=np.array(Image.open(inputfolder/'old-plate-cleanup-mask512.png'))>0
  # Expand the existing steel seed through its neutral highlights, not through skin/hair.
  originalbody=np.array(Image.open(inputfolder/'BODY-original512.png').convert('RGBA'));brgb=originalbody[:,:,:3].astype('int16');seedold=np.array(Image.open(inputfolder/'old-plate-core-mask512.png'))>0;yy0,xx0=np.mgrid[:512,:512];sx0,sy0=row['shoulder_expected_native512'];broad=(originalbody[:,:,3]>64)&(brgb.mean(2)>90)&(np.ptp(brgb,axis=2)<65)&(abs(xx0-sx0)<36)&(abs(yy0-sy0)<36)&~protect;bl,bn=label(broad,np.ones((3,3)));touched=[int(v) for v in np.unique(bl[seedold]) if v];expanded=np.isin(bl,touched) if touched else np.zeros((512,512),bool);oldmask2=np.array(Image.fromarray((expanded*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0;oldmask2&=(originalbody[:,:,3]>0)&~protect;oldmask|=oldmask2
  scope=np.array(Image.open(inputfolder/'proposed-scope-mask512.png').filter(ImageFilter.MaxFilter(13)))>0;scope|=oldmask|metal;scope&=~protect
  if selection.get('actual_body_cap_registration'):
   from register_cap_source import register
   if not expanded.any():raise ValueError('Missing actual BODY right metal to register')
   before=aa.copy();aa,kept,proof=register(aa,expanded);visible=np.array(Image.fromarray((expanded*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)))>0;Image.fromarray(before).save(folder/'PAULDRON-before-actual-BODY-registration512.png');Image.fromarray((visible*255).astype('uint8')).save(folder/'actual-BODY-cap-visible-aperture512.png');put(folder/'actual-BODY-shoulder-registration.json',{**proof,'old_BODY_and_metal_underlay_retained':True,'not_3D_anchor_override_of_actual_pixels':True});assembly=Image.fromarray(aa);assembly.save(folder/'PAULDRON-and-socket-complete512.png');metal,core=plate_mask(aa,np.array(row['shoulder_expected_native512']));scope=visible&~protect;oldmask=np.zeros((512,512),bool)
  if farvisible is not None:scope=farvisible&~protect;oldmask=np.zeros((512,512),bool)
  # Only real source in declared local scope is eligible; keep complete source separately.
  cap=aa.copy();cap[~metal|~scope]=0;socket=aa.copy();socket[metal|~scope]=0;body=np.array(Image.open(inputfolder/'BODY-original512.png').convert('RGBA'));bodybefore=body.copy();supportbody=np.array(Image.open(inputfolder/'support-body-mask512.png'))>0
  # Restore only shoulder cloth from this same AI BODY, not blanket navy paint.
  rgb=bodybefore[:,:,:3].astype('int16');clothsource=(bodybefore[:,:,3]>=160)&~oldmask&(rgb.mean(2)<80)&(rgb[:,:,2]-rgb[:,:,0]>8);dist,indices=distance_transform_edt(~clothsource,return_indices=True)
  # Follow the actual navy torso edge; 3D support alone left a false low shoulder bump.
  yy,xx=np.mgrid[:512,:512];sx,sy=row['shoulder_expected_native512'];lower=clothsource&(abs(xx-sx)<70)&(yy>sy+15)&(yy<sy+50);ys,xs=np.where(lower);torso_x=float(np.median(xs)) if len(xs)>10 else float(row['head_expected_native512'][0]);side=float(row['old_plate_graphic_center'][0])-torso_x;actualsupport=np.zeros((512,512),bool);bounds=[]
  for y in np.where(oldmask.any(1))[0]:
   band=clothsource[max(0,y-2):min(512,y+3)]&((abs(xx[max(0,y-2):min(512,y+3)]-torso_x)<40));by,bx=np.where(band)
   if len(bx)<3:continue
   edge=float(np.percentile(bx,5 if side<0 else 95));actualsupport[y]=(xx[y]>=edge-2) if side<0 else (xx[y]<=edge+2);bounds.append({'y':int(y),'actual_cloth_side_x':edge})
  # Preserve real inner chest connection. A recorded outer trim handles the S02 ledge.
  fill=oldmask&supportbody&(dist<=14);trimrules=read(r/'contracts/outer-cloth-trim-v1.json').get(d,{}).get(key);trimmask=np.zeros((512,512),bool)
  if trimrules:
   tm=Image.new('L',(512,512));ImageDraw.Draw(tm).polygon([tuple(v) for v in trimrules['polygon_native512']],fill=255);trimmask=(np.array(tm)>0)&oldmask;fill&=~trimmask
  innerfix=read(r/'contracts/inner-cloth-restoration-v1.json').get(d,{}).get(key)
  if innerfix:
   bx0,by0,bx1,by1=innerfix['box_native512'];inner=np.zeros((512,512),bool);inner[by0:by1,bx0:bx1]=True;fill|=inner&oldmask&(dist<=14)&~protect
  clear=oldmask&~fill;body[clear]=0;body[fill,:3]=bodybefore[indices[0][fill],indices[1][fill],:3]
  fillmap=[{'destination_xy':[int(x),int(y)],'source_xy':[int(indices[1,y,x]),int(indices[0,y,x])]} for y,x in np.argwhere(fill)];put(folder/'BODY-old-cap-cloth-restoration.json',{'source_same_BODY':rel(inputfolder/'BODY-original512.png'),'fill_pixels':int(fill.sum()),'clear_pixels':int(clear.sum()),'maximum_copy_distance_native_px':14,'actual_torso_x_graphic_proxy':torso_x,'actual_navy_side_bounds':bounds,'outer_cloth_trim':trimrules,'outer_trim_pixels':int(trimmask.sum()),'mappings':fillmap,'outside_old_mask_changed_pixels':int((np.any(body!=bodybefore,axis=2)&~oldmask).sum()),'not_generated_new_flat_navy':True});Image.fromarray((fill*255).astype('uint8')).save(folder/'BODY-cloth-copy-mask512.png')
  # New AI socket is a narrow support under metal; full uncut assembly is retained.
  socket[~supportbody]=0
  # Metal stays above proximal sleeve, while natural original head/face stays above it.
  cap[protect]=0;socket[protect]=0;recipe=read(p/row['source_recipe']);armids={'RIGHT-back','RIGHT-front','RIGHT-ARM'};back=[v for v in recipe['layers'] if v['id'] in ['RIGHT-back','RIGHT-ARM']];front=[v for v in recipe['layers'] if v['id']=='RIGHT-front'];layers=[]
  def save_part(name,arr):
   image=Image.fromarray(arr);file=folder/(name+'-1254.png');image.resize((1254,1254),Image.Resampling.LANCZOS).save(file);return {'id':name,'role':'FORMAL_AI_ART','source':rel(file),'sha256':sha(file),'paste_xy':[0,0]}
  layers.extend(back);layers.append(save_part('BODY-old-pauldron-cleared',body));layers.append(save_part('SHOULDER-SOCKET-below-sleeve',socket));layers.extend(front);layers.append(save_part('NEW-PAULDRON-above-sleeve',cap))
  for name,mask in [('PAULDRON-metal',metal),('cap-visible-scope',scope),('BODY-old-plate-erased',oldmask),('protected-head',protect)]:Image.fromarray((mask*255).astype('uint8')).save(folder/(name+'-mask512.png'))
  # Work at512,then retain original final pixels outside the explicit local correction.
  correction=copy.deepcopy(recipe);correction.update({'id':version+'-'+d+'-'+key,'version':version,'direction':d,'frame':key,'layers':layers,'pivot':contract['pivot'],'new_cap_job':job.name,'source_provenance':provenance,'raw_source_cell':box,'native_crop':row['crop_native512'],'uniform_scale_only':True,'owner_acceptance':'NOT_REVIEWED'})
  recomposed,log=compose_locked(correction,p);oldfile=p/row['baseline_image'];old=np.array(Image.open(oldfile).convert('RGBA'));new=np.array(recomposed);change_scope=np.array(Image.fromarray(((scope|oldmask)*255).astype('uint8')).resize((1254,1254),Image.Resampling.NEAREST))>0;delta=np.any(new!=old,axis=2);new[~change_scope]=old[~change_scope]
  # Standard compose_locked replay: untouched original outside, ordered AI layers inside.
  original_outside=old.copy();original_outside[change_scope]=0;outsidefile=folder/'ORIGINAL-outside-repair1254.png';Image.fromarray(original_outside).save(outsidefile);scoped=[{'id':'ORIGINAL-outside-repair','role':'FORMAL_AI_ART','source':rel(outsidefile),'sha256':sha(outsidefile),'paste_xy':[0,0]}]
  for layer in layers:
   full0=Image.new('RGBA',(1254,1254));full0.alpha_composite(Image.open(p/layer['source']).convert('RGBA'),tuple(layer['paste_xy']));pixels0=np.array(full0);pixels0[~change_scope]=0;file0=folder/(layer['id']+'-SCOPED1254.png');Image.fromarray(pixels0).save(file0);scoped.append({**layer,'source':rel(file0),'sha256':sha(file0),'paste_xy':[0,0]})
  correction['unscoped_source_layers']=layers;correction['layers']=scoped;correction['forbidden_guide_raster_sha256']=list(set(correction.get('forbidden_guide_raster_sha256',[]))|{sha(f) for f in (r/f'guides/{d}').glob('*.png')});final,finallog=compose_locked(correction,p);assert np.array_equal(np.array(final),new);assert not np.any((np.array(final)!=old)[~change_scope]);Image.fromarray((change_scope*255).astype('uint8')).save(folder/'replacement-mask1254.png');file=dest/f'{d}-{key}.png';final.save(file);correction.update({'final_sha256':sha(file),'local_replacement':{'baseline':row['baseline_image'],'baseline_sha256':row['baseline_sha256'],'mask':rel(folder/'replacement-mask1254.png'),'outside_mask_RGBA_difference':0},'raster_reads_in_local_export':finallog['raster_reads'],'guide_raster_reads':0});put(file.with_suffix('.json'),correction)
  overlap=int(((np.array(Image.open(inputfolder/'RIGHT-visible512.png'))[:,:,3]>40)&(cap[:,:,3]>40)).sum());report={'frame':key,'new_metal_source_pixels':int(core.sum()),'new_cap_visible_pixels':int((cap[:,:,3]>40).sum()),'cap_above_sleeve_overlap_pixels':overlap,'old_body_cap_erased_pixels':int(oldmask.sum()),'socket_pixels':int((socket[:,:,3]>40).sum()),'changed_final_pixels':int((np.any(new!=old,axis=2)).sum()),'outside_mask_RGBA_difference':0,'plate_layer_index':len(layers)-1,'all_arm_layers_before_cap':True,'guide_raster_reads':0,'aesthetic_acceptance':'NOT_REVIEWED'};put(folder/'composition-check.json',report);results.append(report)
  event(d,key,version,'compose',[file,file.with_suffix('.json'),folder/'composition-check.json'],'清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。',[{'name':'outside_scope_rgba','verdict':'PASS'},{'name':'cap_join_visual','verdict':'NOT_RUN'}])
 shutil.copyfile(dest/f'{d}-F01.png',dest/f'{d}-F08.png');reuse=copy.deepcopy(read(dest/f'{d}-F01.json'));reuse.update({'id':version+'-'+d+'-F08','frame':'F08','reuse':'F01exactbytes'});put(dest/f'{d}-F08.json',reuse)
 preview=r/f'previews/{version}';preview.mkdir(parents=True);boards={name:Image.new('RGBA',(2048,1104),color) for name,color in [('light','#eef2ef'),('dark','#202934'),('saturated','#007f7f')]};timeline=read(p/'action-timeline.json');frames=[];apng=[];sheet=Image.new('RGBA',(5016,2508))
 for i,phase in enumerate(timeline['frames']):
  key=phase['id'];file=dest/f'{d}-{key}.png';im=Image.open(file).convert('RGBA');tile=im.resize((512,512),Image.Resampling.LANCZOS);apng.append(tile);sheet.alpha_composite(im,((i%4)*1254,(i//4)*1254));frames.append({'id':key,'image':rel(file),'sha256':sha(file),'duration_ms':phase['duration_ms']})
  for name,board in boards.items():board.alpha_composite(tile,((i%4)*512,(i//4)*552));ImageDraw.Draw(board).text(((i%4)*512+10,(i//4)*552+516),d+' '+key+' '+phase['phase'],font=font,fill='#21443d' if name=='light' else 'white')
 for name,board in boards.items():board.save(preview/f'{d}-contact-{name}.png')
 sheet.save(dest/f'{d}-spritesheet-4x2.png');apng[0].save(preview/f'{d}-cycle.apng',format='PNG',save_all=True,append_images=apng[1:],duration=contract['duration_ms'],loop=0,disposal=1,blend=0);put(dest/f'{d}-sequence.json',{'action':'atk01','direction':d,'frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],'total_duration_ms':745});put(r/f'checks/{version}/composition.json',{'raw_sha256':sha(job/'raw.png'),'source_provenance':provenance,'rows':results,'owner_acceptance':'NOT_REVIEWED'});print(json.dumps({'version':version,'frames':8,'new_calls_in_this_process':0,'review':'REQUIRED'}))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('direction');parser.add_argument('--version',required=True);args=parser.parse_args();main(args.direction,args.version)
