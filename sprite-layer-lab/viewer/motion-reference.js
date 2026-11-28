// A read-only reference overlay; never shifts/recentres the sprite pixels.
(()=>{'use strict';
 const stage=document.getElementById('animation-stage'),note=document.getElementById('motion-reference-note'),toggle=document.getElementById('show-ground-reference');
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.classList.add('motion-reference-overlay');svg.setAttribute('aria-label','固定世界地面投影與宣告pivot');svg.setAttribute('preserveAspectRatio','xMidYMid meet');stage.append(svg);
 const cache=new Map();let ticket=0,last=null;
 const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
 async function read(path){if(!path)return null;if(!cache.has(path))cache.set(path,fetch(path,{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null));return cache.get(path);}
 async function reference(version,frame){
  if(!frame)return null;const [recipe,camera]=await Promise.all([read(frame.composition_record),read(version?.scene_camera)]);
  let canvas=recipe?.canvas,pivot=recipe?.pivot;
  if(version?.artifact_kind==='GEOMETRY_GUIDE'&&camera){canvas=camera.cell;pivot=camera.origin;}
  if(!point(canvas)||!point(pivot)||canvas.some(v=>v<=0))return null;
  const world=!!camera?.world_origin?.startsWith('root ground');
  let ground=null,groundSource=null,declarationIssue=null;
  const declared=frame.motion_reference;
  if(declared!=null){
   const compatible=point(declared.canvas)&&point(declared.pivot)&&declared.canvas.every((v,i)=>v===canvas[i])&&declared.pivot.every((v,i)=>v===pivot[i]);
   if(compatible&&Number.isFinite(declared.ground_y)&&declared.ground_y>=0&&declared.ground_y<=canvas[1]){ground=[pivot[0],declared.ground_y];groundSource='frame.motion_reference';}
   else declarationIssue='每格地面宣告與實際配方不符或座標無效，未畫地面線。';
  }else if(world&&point(camera.cell)&&point(camera.origin)){
   const scale=[canvas[0]/camera.cell[0],canvas[1]/camera.cell[1]];if(Math.abs(scale[0]-scale[1])<1e-6){ground=[camera.origin[0]*scale[0],camera.origin[1]*scale[1]];groundSource='version.scene_camera';}
  }
  return {canvas,pivot,ground,groundSource,declarationIssue,worldMotion:point(recipe?.root_motion_px)?recipe.root_motion_px:null,rootMotionOwner:declared?.root_motion_owner==='RUNTIME'||recipe?.world_displacement==='RUNTIME_OWNED_NOT_BAKED'?'RUNTIME':null,source:frame.composition_record};
 }
 function node(tag,attrs){const el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el;}
 function draw(data){
  svg.replaceChildren();svg.style.display=toggle.checked&&data?'block':'none';if(!data)return;
  const {current,base}=data,[w,h]=current.canvas;svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
  if(current.ground&&!current.declarationIssue){svg.append(node('line',{x1:0,x2:w,y1:current.ground[1],y2:current.ground[1],stroke:'#e49a32','stroke-width':2,'stroke-dasharray':'9 6','vector-effect':'non-scaling-stroke'}));const text=node('text',{x:12,y:current.ground[1]-12,fill:'#a6650c','font-size':w/35});text.textContent=current.groundSource==='frame.motion_reference'?'宣告的地面基準':'世界原點地面投影';svg.append(text);}
  if(base){const [x,y]=base.pivot,r=w/70;svg.append(node('path',{d:`M${x-r} ${y}H${x+r}M${x} ${y-r}V${y+r}`,stroke:'#188878','stroke-width':2,'vector-effect':'non-scaling-stroke'}));}
  svg.append(node('circle',{cx:current.pivot[0],cy:current.pivot[1],r:w/150,fill:'none',stroke:'#147e99','stroke-width':2,'vector-effect':'non-scaling-stroke'}));
 }
 window.updateMotionReference=async(version,frame,firstFrame)=>{
  const mine=++ticket;last=null;draw(null);note.textContent='讀取本格宣告的地面／pivot座標…';const [current,initial]=await Promise.all([reference(version,frame),reference(version,firstFrame)]);if(mine!==ticket)return;
  if(!current){last=null;draw(null);note.textContent='當格尚無可核對的畫布／pivot宣告；不以alpha包圍盒猜測。';return;}
  const base=initial&&current.canvas.every((v,i)=>v===initial.canvas[i])?initial:null;
  const comparisonIssue=!initial?'首格無可核對配方／pivot，僅顯示當格，未作首格對照。':!base?'首格畫布尺寸不同，僅顯示當格，未縮放或置中。':'';
  last={current,base};draw(last);svg.dataset.version=version.id;svg.dataset.frame=frame.id;const pivotNote=base?'pivot相對首格 Δ['+current.pivot.map((v,i)=>(v-base.pivot[i]).toFixed(2)).join(', ')+']px。':'當格pivot ['+current.pivot.join(', ')+']px。'+comparisonIssue;
  const groundNote=current.declarationIssue||(current.ground?'橘線來自'+(current.groundSource==='frame.motion_reference'?'本格宣告的地面基準':'相機世界原點地面投影')+'，不是兩腳同Y落地線。':'本格地面定義未提供。');
  const groundComparison=current.ground&&base?.ground&&current.ground[1]!==base.ground[1]?'地面相對首格 Δy='+(current.ground[1]-base.ground[1]).toFixed(2)+'px；須另核固定地面契約。':base?.declarationIssue&&!current.declarationIssue?'首格地面宣告無效，未作首格地面對照。':'';
  const motionNote=current.worldMotion?'已宣告世界位移 ['+current.worldMotion.join(',')+']px，尚未套用到圖像。':current.rootMotionOwner==='RUNTIME'?'世界位移由引擎管理；此預覽未套用世界位移。':'世界位移未提供，預覽保留原始固定格。';
  note.textContent=`宣告畫布 ${current.canvas.join('×')}；${pivotNote}${groundNote}${groundComparison}${motionNote}圖內弓步與真實落足需另查；此疊圖不是測量通過。`;
 };
 toggle.addEventListener('change',()=>draw(last));
})();
