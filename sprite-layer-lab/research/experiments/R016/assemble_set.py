"""Select immutable per-view results; retain W/SW byte-for-byte from R015."""
from pathlib import Path
import copy,hashlib,json,shutil,sys
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
rel=lambda f:f.relative_to(p).as_posix();url=lambda f:'../'+rel(f)
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
version=sys.argv[1] if len(sys.argv)>1 else 'R016-V001';selection_file=r/'contracts/selected-directions-v2.json' if (r/'contracts/selected-directions-v2.json').exists() else r/'contracts/selected-directions-v1.json';selected=read(selection_file)
catfile=p/'viewer/catalog.json';old=catfile.read_bytes();cat=json.loads(old)
assert not any(v['id']==version for v in cat['versions'])
dest=r/f'composites/{version}';dest.mkdir(parents=True,exist_ok=False)
preview=r/f'previews/{version}';preview.mkdir(parents=True,exist_ok=False)
export=r/f'exports/{version}';export.mkdir(parents=True,exist_ok=False)
baseline=next(v for v in cat['versions'] if v['id']=='R015-V001')
contract=read(r/'contracts/production-v1.json');manifest=[];directions={}
overview=Image.new('RGBA',(2048,1104),'#eef2ef');font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',20)
guides={sha(f) for f in (r/'guides').rglob('*.png')}
for di,d in enumerate(['N','NE','E','SE','S','SW','W','NW']):
 source_version=selected['directions'][d]['version']
 entry=next(v for v in cat['versions'] if v['id']==source_version)
 row=copy.deepcopy(entry['directions'][d]);frames=[];tiles=[]
 for frame in row['frames']:
  key=frame['id'];source=p/frame['image'].removeprefix('../');file=dest/f'{d}-{key}.png'
  shutil.copyfile(source,file);assert sha(source)==sha(file)
  recipe=read(p/frame['composition_record'].removeprefix('../'))
  recipe.update({'id':f'{version}-{d}-{key}','version':version,'direction':d,'frame':key,'selected_from':{'version':source_version,'image':rel(source),'sha256':sha(source)},'final_sha256':sha(file),'owner_acceptance':'NOT_REVIEWED'})
  recipe['forbidden_guide_raster_sha256']=sorted(set(recipe.get('forbidden_guide_raster_sha256',[]))|guides)
  put(file.with_suffix('.json'),recipe)
  frame.update({'image':url(file),'composition_record':url(file.with_suffix('.json')),'verdict':'沿用R015原像素' if d in ['W','SW'] else '獨立肩甲覆袖根；局部修正候選'})
  frame['sources'].append({'label':'本輪選版與已知限制','path':url(selection_file)})
  frame['sources'].append({'label':'本輪逐步方法／改善與不足','path':url(r/'WORKFLOW.md')})
  item={'direction':d,'frame':key,'image':rel(file),'sha256':sha(file),'duration_ms':frame['duration_ms'],'selected_from_version':source_version,'shoulder_repaired':d not in ['W','SW']}
  manifest.append(item);frames.append({'id':key,'image':rel(file),'sha256':sha(file),'duration_ms':frame['duration_ms']});tiles.append(Image.open(file).convert('RGBA'))
 put(dest/f'{d}-sequence.json',{'action':'atk01','direction':d,'frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],'total_duration_ms':745,'owner_acceptance':'NOT_REVIEWED'})
 sheet=Image.new('RGBA',(5016,2508))
 for i,im in enumerate(tiles):sheet.alpha_composite(im,((i%4)*1254,(i//4)*1254))
 sheet.save(export/f'{d}-spritesheet-4x2.png')
 anim=[im.resize((512,512),Image.Resampling.LANCZOS) for im in tiles]
 anim[0].save(preview/f'{d}-cycle.apng',format='PNG',save_all=True,append_images=anim[1:],duration=contract['duration_ms'],loop=0,disposal=1,blend=0)
 board=Image.new('RGBA',(2048,1104),'#eef2ef')
 for i,im in enumerate(anim):
  board.alpha_composite(im,((i%4)*512,(i//4)*552));ImageDraw.Draw(board).text(((i%4)*512+12,(i//4)*552+516),d+' / '+f'F{i+1:02}',font=font,fill='#21443d')
 board.save(preview/f'{d}-contact-light.png');row['contact_sheet']=url(preview/f'{d}-contact-light.png')
 row['status']='SHOULDER_REPAIR_COMPOSITED';row['note']=selected['directions'][d]['note']
 for frame in row['frames']:frame['sources'].append({'label':'本輪 745ms APNG','path':url(preview/f'{d}-cycle.apng')})
 overview.alpha_composite(anim[4],((di%4)*512,(di//4)*552));ImageDraw.Draw(overview).text(((di%4)*512+12,(di//4)*552+516),d+' / F05'+(' / retained' if d in ['W','SW'] else ''),font=font,fill='#21443d')
 directions[d]=row
overview.save(preview/'eight-directions-F05.png')
put(dest/'all-frames-manifest.json',{'version':version,'logical_frames':64,'repaired_frames':48,'retained_W_SW_frames':16,'unique_png_sha256':len({v['sha256'] for v in manifest}),'frames':manifest})
put(export/'atlas.json',{'action':'atk01','directions':list(directions),'canvas':contract['canvas'],'pivot':contract['pivot'],'frame_grid':[4,2],'frame_order':contract['frame_ids'],'duration_ms':contract['duration_ms'],'cycle_ms':745,'root_motion_owner':'RUNTIME','runtime_world_displacement':'NOT_SUPPLIED_NOT_BAKED','collision_center':'UNKNOWN_NOT_INFERRED_FROM_PIVOT','images':[{'direction':d,'sheet':d+'-spritesheet-4x2.png','sha256':sha(export/f'{d}-spritesheet-4x2.png')} for d in directions],'frames':manifest,'owner_acceptance':'NOT_REVIEWED'})
entry={'id':version,'label':'R016-V001 · 八方向／獨立肩甲覆袖根','artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'ART_REVIEW','review_ready':False,'record':url(r/'00_README.md'),'method_version':'0.16','scene_camera':baseline['scene_camera'],'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'沿用同一 Luna；底層影像模型未公開。六向新肩甲，W/SW保留R015。'},'directions':directions,'owner_acceptance':'NOT_REVIEWED','notes':'肩甲接合修正試作；原手部、腳部及解剖限制仍依R015，不宣告全面正確。'}
put(dest/'index.json',entry);(r/f'history/catalog-before-{version}-{hashlib.sha256(old).hexdigest()}.json').write_bytes(old)
cat['versions'].append(entry);cat['review_readiness']={'ready_count':0,'status':'ART_REVIEW','message':'R016六向肩甲置於袖根上；W/SW原圖保留。逐格、動畫、圖層與修正前比較都在同一頁。','record':url(r/'ASSESSMENT.md')}
catfile.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'published':version,'directions':8,'frames':64,'repaired':48,'W_SW_retained':16,'owner_accepted':0}))
