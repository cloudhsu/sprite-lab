"""Second/final bounded boot call: retain organic art, correct graphic pose drift."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
revise='--revise-unsubmitted-draft' in sys.argv
if revise:assert not (root/'attempts/R009-NW-F05-BOOT-STYLE-A02/request.json').exists()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and revise:
  history=root/'history/input-drafts'/(p.stem+'-'+sha(p)+p.suffix);history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(p.read_bytes())
 with p.open('w' if revise else 'x',encoding='utf-8') as f:
  if isinstance(v,str):f.write(v)
  else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
old=root/'inputs/boot-edit-target.png';target=root/'attempts/R009-NW-F05-BOOT-STYLE-A01/raw.png';a=np.array(Image.open(old).convert('RGBA'))[:,:,3]
diagram=Image.new('RGB',(1254,1254),'#f4f5ed');draw=ImageDraw.Draw(diagram);font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',19)
samples={};calf={}
for side,xs,rows,xspan in [('L',[210,280,350],[380,450],(0,627)),('R',[840,920,1000],[400,520],(627,1254))]:
 pts=[]
 for x in xs:
  ys=np.flatnonzero(a[450:930,x]>=192)+450;assert len(ys);pts.append([x,int(ys.max())])
 samples[side]=pts;centres=[]
 for y in rows:
  xx=np.flatnonzero(a[y,xspan[0]:xspan[1]]>=192)+xspan[0];assert len(xx);centres.append([float((xx.min()+xx.max())/2),y])
 calf[side]=centres;draw.line([tuple(p) for p in pts],fill='#087f8c',width=5)
 for i,p in enumerate(pts):draw.ellipse((p[0]-7,p[1]-7,p[0]+7,p[1]+7),fill='#087f8c');draw.text((p[0]-23,p[1]+18),str(i+1),font=font,fill='#087f8c')
 draw.line([tuple(p) for p in centres],fill='#ad5b24',width=5)
 for p in centres:draw.ellipse((p[0]-6,p[1]-6,p[0]+6,p[1]+6),fill='#ad5b24')
draw.text((30,35),'POSITION GUIDE ONLY / DO NOT RENDER MARKERS',font=font,fill='#23483f')
draw.text((30,78),'Teal: target sole-edge proxies; brown: target shin-centre proxies.',font=font,fill='#23483f')
draw.text((30,110),'Keep NW oblique projection; natural curved leather contours, not old boxes.',font=font,fill='#23483f')
path=root/'inputs/sole-and-shin-position-guide.png'
if path.exists() and revise:
 history=root/'history/input-drafts'/(path.stem+'-'+sha(path)+path.suffix);history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(path.read_bytes())
diagram.save(path)
put(root/'contracts/orientation-retry-v2.json',{'created_at_utc':datetime.now(timezone.utc).isoformat(),'call_number':2,'generation_stop_after_this_call':True,
 'A01_result':'Bootstyleimproved;soleprojectionflattenedandgraphicsolepositionsshifted;notfullposePASS.',
 'target_reference':str(target),'target_reference_sha256':sha(target),'guide_source':str(old),'guide_source_sha256':sha(old),
 'sole_edge_graphic_samples':samples,'shin_graphic_centres':calf,
 'semantic_limit':'Boundarygraphicproxies,notanatomicaljointsortruegroundcontacts.Curvedsilhouetteisallowed;noboneclaim.',
 'new_reference_change':'MaterialstylecomesfromA01itself.Otherwholebootstyleposeisremoved;explicitpositionguidenotallowedasfinalraster.'})
job=root/'attempts/R009-NW-F05-BOOT-STYLE-A02';job.mkdir(parents=True,exist_ok=revise)
positions='\n'.join(f'{side} tile: sole edge samples {pts}; shin-centre samples {calf[side]}.' for side,pts in samples.items())
prompt=f'''NW F05: leading anatomicalLEFT foot in left tile,rear anatomicalRIGHT foot in right tile.No hands or weapons.
Same dark fitted leather boots,clean2D outlined game art,flat colors and two-step cel shading.
Use case: precise-object-edit.
Image1 EDIT TARGET: {target}
Image2 POSITION/PROJECTION GUIDE ONLY: {path}

Image1 already has the desired rounded leather toes,natural ankle folds and modest thin soles. KEEP that organic style. Its remaining error is that the boot sole projection became too flat and the front sole rose. Correct the two boot fragments back to the original NW30degree oblique view using Image2's shin-centre and sole-edge samples. The heel and sole should recede diagonally,not become horizontal side-view feet. Show the appropriate upper vamp/instep planes of this oblique view. Keep both current tile origins,scale and calf top cuts;do not recenter or fill the unused canvas.

All coordinates are in the1254x1254 sheet:
{positions}
The teal guide points describe the intended sole plane position and slant;the brown points fix the shin placement. New curved contours need not hit every old box-corner pixel,but maintain this overall oblique sole slant,foot facing and mid-sole position. The original block shape is NOT requested. Do not change the upper calves or lunge geometry to make the shoes fit. Do not use a different reference camera. Do not mirror the tiles,rotate both feet to horizontal,add body parts or exaggerate boot size.

Output exactly one1254x1254 RGBA sheet with the same two partial lower legs,real transparency and no other art. None of Image2's marks,numbers,lines,colors or background belongs in the result. No square brick soles,no cube toes,no floor/shadow,no text or labels. This is the final bounded repair attempt for this test;preserve the natural art and correct only the projection/position.'''
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'frame':'F05','direction':'NW','part':'BOOT-PAIR-ORIENTATION-RETRY',
 'ordered_references':[{'role':'Organicbootsedit target','path':str(target),'sha256':sha(target)},{'role':'POSE_COORDINATE_GUIDE_ONLY_NOT_FINAL_ART','path':str(path),'sha256':sha(path)}],
 'layout_contract':'contracts/boot-tile-layout-v1.json','repair_contract':'contracts/orientation-retry-v2.json','max_call_number':2,'final_candidate':False})
print(json.dumps({'job':job.name,'sole_samples':samples,'shin_samples':calf}))
