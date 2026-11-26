"""Keep complete RIGHT sources; correct only their proximal visible fragments."""
from pathlib import Path
import argparse,copy,hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
parser=argparse.ArgumentParser();parser.add_argument('--version',default='R014-V005');parser.add_argument('--restore-body-contour',action='store_true');parser.add_argument('--restore-f01-body-contour',action='store_true');parser.add_argument('--canonical-pivot',action='store_true');args=parser.parse_args()
version=args.version;base=r/'composites/R014-V004';dest=r/'composites'/version;dest.mkdir(parents=True,exist_ok=False);rows=[]
canonical_pivot=read(r.parent/'R013/composites/R013-V003/NW-F05.json')['pivot']
for key in [f'F{i:02}' for i in range(1,8)]:
 recipe=copy.deepcopy(read(base/f'NW-{key}.json'));recipe.update({'version':version,'frame':key,'base_version':'R014-V004'})
 if args.canonical_pivot:
  recipe['pivot_serialization_amendment']={'original':recipe['pivot'],'canonical':canonical_pivot,'no_pixel_shift':True,'reason':'Equivalentfloatingcameraorigin serialized3.92e-10pxapart;canonicalize to retainedF05.'}
  recipe['pivot']=canonical_pivot
 if key in ['F01','F06']:
  folder=r/f'formal-layers/{version}/{key}';folder.mkdir(parents=True,exist_ok=True);combined=np.zeros((1254,1254),bool);source_masks=[]
  yy,xx=np.mgrid[:1254,:1254];root=np.array(recipe['RIGHT_registration']['target_plate_proxy_1254'])
  for layer in recipe['layers']:
   if not layer['id'].startswith('RIGHT-'):continue
   source=p/layer['source'];a=np.array(Image.open(source).convert('RGBA'));rgb=a[:,:,:3].astype('int16');alpha=a[:,:,3];excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
   proximal=(xx-root[0])**2+(yy-root[1])**2<=35**2
   contamination=proximal&(alpha>0)&(excess>20)
   if key=='F06':
    roi=(xx>=576)&(xx<636)&(yy>=500)&(yy<580) if args.restore_body_contour else (xx>=578)&(xx<634)&(yy>=515)&(yy<568)
    navy=(rgb[:,:,0]<115)&(rgb[:,:,1]<115)&(rgb[:,:,2]<165)&(alpha>0)
    hidden_cap=roi&(alpha>0) if args.restore_body_contour else roi&navy
   else:hidden_cap=np.zeros(alpha.shape,bool)
   if key=='F01' and args.restore_f01_body_contour:hidden_cap|=(xx>=666)&(xx<681)&(yy>=523)&(yy<540)&(alpha>0)
   mask=contamination|hidden_cap;out=a.copy();out[mask]=0
   assert np.array_equal(a[~mask],out[~mask]);path=folder/(layer['id']+'-visibility-corrected.png');Image.fromarray(out).save(path);Image.fromarray((mask*255).astype('uint8')).save(folder/(layer['id']+'-visibility-mask.png'))
   source_masks.append({'id':layer['id'],'original_source':rel(source),'original_sha256':sha(source),'masked_source_pixels':int(mask.sum()),
    'mask':rel(folder/(layer['id']+'-visibility-mask.png')),'outside_mask_RGBA_difference':0,'complete_unoccluded_source_changed':False})
   combined|=mask;layer['source']=rel(path);layer['sha256']=sha(path)
  recipe['shoulder_visibility_correction']={'F06_ROI':([576,500,636,580] if args.restore_body_contour else [578,515,634,568]) if key=='F06' else None,
   'scope':'Proximal navy sleeve-cap fragment is behind the actual retainedBODYshoulderplate;mask its excess instead of shifting hand/blade. Isolated proximal magenta contamination alpha excluded.',
   'not_geometry_RGB_or_rectangle_outline_clipping':True,'no_hand_blade_foot_body_or_F05_moved':True,'layers':source_masks}
  Image.fromarray((combined*255).astype('uint8')).save(folder/'combined-visibility-mask.png')
 final,log=compose_locked(recipe,p);path=dest/f'NW-{key}.png';final.save(path);recipe['final_sha256']=sha(path);put(dest/f'NW-{key}.json',recipe)
 replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(final),np.array(replay))
 if key=='F06' and args.restore_body_contour:
  bodylayer=next(v for v in recipe['layers'] if v['id'].startswith('BODY'));bodypixels=np.array(Image.open(p/bodylayer['source']).convert('RGBA'))
  assert np.array_equal(np.array(final)[500:580,576:636],bodypixels[500:580,576:636]),'Restore actualBODYantialiascontour,not a cut rectangle.'
 if key=='F01' and args.restore_f01_body_contour:
  bodylayer=next(v for v in recipe['layers'] if v['id'].startswith('BODY'));bodypixels=np.array(Image.open(p/bodylayer['source']).convert('RGBA'))
  assert np.array_equal(np.array(final)[523:540,666:681],bodypixels[523:540,666:681])
 old=np.array(Image.open(base/f'NW-{key}.png').convert('RGBA'));new=np.array(final);delta=np.any(old!=new,axis=2)
 if key in ['F01','F06']:
  assert not(delta&~combined).any();affected=int(delta.sum())
 else:assert not delta.any();affected=0
 log.update({'output_sha256':sha(path),'replay_RGBA_difference_pixels':0,'changed_final_pixels_vsV004':affected,'all_outside_visibility_mask_unchanged':True})
 put(r/f'checks/{version}/{key}-export.json',log);rows.append({'frame':key,'changed_final_pixels':affected,'output_sha256':sha(path),'outside_mask_changed':0})
source=dest/'NW-F01.png';shutil.copyfile(source,dest/'NW-F08.png');recipe=copy.deepcopy(read(dest/'NW-F01.json'));recipe.update({'frame':'F08','reuse':{'source':rel(source),'sha256':sha(source),'no_new_generation':True}});put(dest/'NW-F08.json',recipe)
timeline=read(p/'action-timeline.json');preview=r/'previews'/version;preview.mkdir(parents=True,exist_ok=True);boards={name:Image.new('RGBA',(2048,1104),color) for name,color in [('light','#eef2ef'),('dark','#202934')]};font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18);frames=[];apng=[];gif=[];strip=Image.new('RGBA',(4096,512));sheet=Image.new('RGBA',(5016,2508));grid=Image.new('RGBA',(2048,1024))
for index,phase in enumerate(timeline['frames']):
 key=phase['id'];source=dest/f'NW-{key}.png';im=Image.open(source).convert('RGBA');tile=im.resize((512,512),Image.Resampling.LANCZOS);strip.alpha_composite(tile,(index*512,0));sheet.alpha_composite(im,((index%4)*1254,(index//4)*1254));grid.alpha_composite(tile,((index%4)*512,(index//4)*512));apng.append(tile)
 for name,board in boards.items():board.alpha_composite(tile,((index%4)*512,(index//4)*552));ImageDraw.Draw(board).text(((index%4)*512+10,(index//4)*552+516),key+' '+phase['phase'],font=font,fill='#21443d' if name=='light' else '#eef2ef')
 bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(tile);gif.append(bg.convert('RGB'));frames.append({'id':key,'image':rel(source),'sha256':sha(source),'duration_ms':phase['duration_ms']})
for name,board in boards.items():board.save(preview/f'NW-contact-{name}.png')
strip.save(preview/'NW-strip-512.png');grid.save(preview/'NW-grid-512.png');sheet.save(dest/'NW-spritesheet-4x2.png');durations=[f['duration_ms'] for f in frames]
apng[0].save(preview/'NW-cycle.apng',format='PNG',save_all=True,append_images=apng[1:],duration=durations,loop=0,disposal=1,blend=0)
gif[0].save(preview/'NW-cycle.gif',save_all=True,append_images=gif[1:],duration=durations,loop=0,disposal=2)
actual=Image.open(preview/'NW-cycle.apng');timing=[]
for i in range(actual.n_frames):actual.seek(i);timing.append(actual.info['duration'])
assert timing==durations
put(dest/'sequence.json',{'action':'atk01','direction':'NW','frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],
 'total_duration_ms':745,'APNG_duration_read_back_ms':timing,'APNG_total_ms':sum(timing),'F08_F01_byte_identical':frames[0]['sha256']==frames[-1]['sha256'],
 'unique_final_hashes':len({v['sha256'] for v in frames}),'owner_acceptance':'NOT_REVIEWED','right_hand_anatomy':'UNKNOWN','GIF_timing':'10msquantization;HTML/APNGexact745ms',
 'F06_body_hold':'F05BODY/LEFT/boots95ms,newRIGHTfollowthrough;minororiginalbodyleanchangeomitted'})
put(r/f'checks/{version}/visibility-correction.json',{'base':'R014-V004','new_generation_calls':0,'rows':rows,'F08_reuse':'F01','scope':'onlysourcevisibility/magentaalpha;fullRIGHTsourcesandalloldversionspreserved'})
print(json.dumps({'version':version,'frames':8,'changes':rows,'new_generation_calls':0}))
