'use strict';
const $ = id => document.getElementById(id);
const directions = ['N','NE','E','SE','S','SW','W','NW'];
const state = { catalog:null, directionAuthority:null, version:null, direction:'NW', frame:0, playing:false, timer:null, nextFrameAt:null };
const poseViewer=new window.Pose3DViewer();
let locationTimer=null;
function localURL(path) {
  const url = new URL(path, location.href);
  if (url.origin !== location.origin || !['http:','https:'].includes(url.protocol)) throw new Error('來源必須在本機實驗站內');
  return url.href;
}
function setLink(element, path) { element.hidden = !path; if(path) element.href=localURL(path); else element.removeAttribute('href'); }
function currentVersion() { return state.catalog?.versions.find(v=>v.id===state.version); }
function currentDirection() { return currentVersion()?.directions?.[state.direction] || {frames:[],status:'NOT_GENERATED'}; }
function frames() { return currentDirection().frames || []; }
function canPlay() { return frames().length>1&&currentDirection().playback_allowed!==false; }
function stop() { clearTimeout(state.timer); state.timer=null; state.nextFrameAt=null; state.playing=false; $('play').textContent='播放'; }
function schedule() {
  clearTimeout(state.timer); if(!state.playing || !canPlay()) return;
  const now=performance.now(), duration=(Number(frames()[state.frame].duration_ms)||150)/Number($('speed').value);
  // Keep rendering work inside the exposure budget; do not accumulate it per frame.
  if(state.nextFrameAt===null || now-state.nextFrameAt>Math.max(250,duration*2)) state.nextFrameAt=now;
  state.nextFrameAt+=duration;
  state.timer=setTimeout(()=>{
    const next=state.frame+1;
    if(next>=frames().length&&currentDirection().playback_mode==='once'){stop();return;}
    selectFrame(next%frames().length,false);schedule();
  },Math.max(0,state.nextFrameAt-performance.now()));
}
function writeLocation() { clearTimeout(locationTimer);locationTimer=setTimeout(()=>{const p=new URLSearchParams({version:state.version||'',direction:state.direction,frame:String(state.frame),inspection:$('inspection').value||'final'});history.replaceState(null,'','#'+p);},200); }
function applyBackground() { for(const id of ['animation-stage','final-stage']) $(id).className='stage '+$('background').value; }
function renderDirections() {
  $('directions').replaceChildren();
  for(const direction of directions){const button=document.createElement('button');button.textContent=direction;button.dataset.direction=direction;button.setAttribute('aria-pressed',String(direction===state.direction));button.addEventListener('click',()=>{stop();state.direction=direction;render();});$('directions').append(button);}
}
function renderStrip() {
  $('filmstrip').replaceChildren();
  if(!frames().length){const p=document.createElement('p');p.className='muted';p.textContent='此方向尚無實際合成格。';$('filmstrip').append(p);return;}
  frames().forEach((frame,index)=>{const button=document.createElement('button');button.className='frame-card';button.dataset.frame=String(index);button.setAttribute('aria-pressed',String(index===state.frame));const image=document.createElement('img');image.src=localURL(frame.image);image.alt=`${state.direction} ${frame.id}`;const title=document.createElement('strong');title.textContent=frame.id;const phase=document.createElement('span');phase.textContent=frame.phase||'未標記相位';button.append(image,title,phase);button.addEventListener('click',()=>{stop();selectFrame(index);});$('filmstrip').append(button);});
}
function renderLayers(frame) {
  $('layers').replaceChildren();$('source-links').replaceChildren();setLink($('composition-record'),frame?.composition_record);
  for(const layer of frame?.layers||[]){const card=document.createElement('div');card.className='layer-card';const link=document.createElement('a');link.href=localURL(layer.image);link.target='_blank';link.rel='noopener';const image=document.createElement('img');image.src=localURL(layer.image);image.alt=layer.id;image.className='checker';link.append(image);const title=document.createElement('strong');title.textContent=layer.label||layer.id;const hash=document.createElement('code');hash.textContent=layer.sha256?`SHA256 ${layer.sha256.slice(0,16)}…`:'雜湊待記錄';card.append(link,title,hash);$('layers').append(card);}
  for(const item of frame?.sources||[]){const link=document.createElement('a');link.href=localURL(item.path);link.target='_blank';link.rel='noopener';link.textContent=item.label+' ↗';$('source-links').append(link);}
  $('layer-note').textContent=frame?(frame.source_only?`本格保留 ${(frame.layers||[]).length} 個未採用的完整部件來源；尚未進入合成。點圖層可開啟原圖。`:`本格實際使用 ${(frame.layers||[]).length} 個來源圖層；前後片段可以引用同一來源。點圖層可開啟原圖。`):'每格依需要拆層，不限制層數；產出後列出實際來源與合成配方。';
}
function renderInspection(frame, rebuild=true) {
  const isGuide=currentVersion()?.artifact_kind==='GEOMETRY_GUIDE';
  const primaryLabel=frame?.primary_label||(isGuide?'色塊＋陰影／3D導引':'最終合成');
  const options=frame?[{id:'final',label:primaryLabel,image:frame.image},...(frame.diagnostics||[])]:[];
  const previous=state.pendingInspection||$('inspection').value||'final';
  if(rebuild){$('inspection').replaceChildren();for(const item of options){const option=document.createElement('option');option.value=item.id;option.textContent=item.label;$('inspection').append(option);}$('inspection').value=options.some(item=>item.id===previous)?previous:'final';}
  state.pendingInspection=null;
  $('inspection').disabled=options.length<2;
  const item=options.find(item=>item.id===$('inspection').value)||options[0];
  if(item){$('final-image').src=localURL(item.image);$('final-title').textContent=item.id==='final'?(frame?.primary_label||(isGuide?'色塊＋陰影／3D導引':'最終合成圖')):item.label;setLink($('download'),item.image);}
  else{$('final-title').textContent='最終合成圖';}
  window.updateCompositePreview?.(frame,{isFinal:item?.id==='final'&&!frame?.source_only,isGuide});
}
function selectFrame(index, sync=true) {
  state.frame=Math.max(0,Math.min(index,frames().length-1));if(!frames().length)state.frame=0;
  const frame=frames()[state.frame];
  $('animated-image').hidden=!frame;$('final-image').hidden=!frame;$('animation-empty').hidden=!!frame;$('final-empty').hidden=!!frame;
  if(frame){$('animated-image').src=localURL(frame.image);$('final-image').src=localURL(frame.image);$('frame-name').textContent=`${state.direction} / ${frame.id} · ${frame.phase||''}`;$('frame-detail').textContent=`${frame.duration_ms||150} ms · ${frame.verdict||'待審閱'}${frame.note?' · '+frame.note:''}`;$('animation-counter').textContent=`${state.direction}  ${state.frame+1} / ${frames().length}`;}
  else{$('animated-image').removeAttribute('src');$('final-image').removeAttribute('src');$('frame-name').textContent='尚未產出';$('frame-detail').textContent='完成合成後顯示實際圖片。';$('animation-counter').textContent='';}
  setLink($('download'),frame?.image);$('scrubber').max=String(Math.max(0,frames().length-1));$('scrubber').value=String(state.frame);$('scrubber').disabled=frames().length<2;$('play').disabled=!canPlay();$('previous').disabled=frames().length<2;$('next').disabled=frames().length<2;
  for(const button of $('filmstrip').querySelectorAll('button')) button.setAttribute('aria-pressed',String(Number(button.dataset.frame)===state.frame));
  renderLayers(frame);renderInspection(frame);poseViewer.update(currentVersion(),frame,state.direction);window.updateMotionReference?.(currentVersion(),frame,frames()[0]);if(sync)writeLocation();
}
function render() {
  const version=currentVersion(), direction=currentDirection();
  if(state.sceneDefaultVersion!==version?.id){$('scene-panel').open=version?.artifact_kind==='GEOMETRY_GUIDE';state.sceneDefaultVersion=version?.id;}
  $('readiness-note').textContent=state.catalog?.review_readiness?.message||'';
  const labels={DIAGNOSTIC_REVIEW:'正式人物試產／診斷草案未驗收',GEOMETRY_GUIDE:'3D動作導引／非完成美術',OWNER_REJECTED_MOTION:'動作未通過／保留失敗對照',REVIEW_REQUIRED:'待審閱',EXPERIMENTAL_REVIEW:'方法試驗／美術待驗收',OWNER_REJECTED:'使用者已否定／失敗對照',NOT_GENERATED:'未產出',GENERATING_REFERENCE:'參考圖生成中',GENERATING_LAYERS:'圖層生成中'};
  labels.MODEL_TRIAL='單格模型試產／未驗收';
  labels.FAIL_SOURCE_SCALE='完整來源比例未通過／未合成';
  const status=direction.status||version?.status||'準備中';
  renderDirections();$('status').textContent=labels[status]||status;$('context-note').textContent=direction.note||version?.note||'等待實際產圖。';setLink($('record-link'),version?.record);
  const depth=state.directionAuthority?.directions?.[state.direction];
  const layerLabels={BODY:'身體',RIGHT_ARM_HAND_SWORD:'完整持劍右臂／右手／劍'};
  $('direction-layer-note').textContent=depth?.default_order?`${state.direction} 預設疊序（底 → 頂）：${depth.default_order.map(id=>layerLabels[id]||id).join(' → ')}。使用者已指定；本格實際部件順序見下方圖層與配方。`:`${state.direction} 疊序尚未驗證；需依方向、姿勢與遮擋分別確認。`;
  $('motion-kind').textContent=direction.sequence_label||'尚無動畫';$('frame-total').textContent=`${state.direction} · ${frames().length} 格`;
  setLink($('gif-link'),frames().length?(direction.preview_gif||version?.preview_gif):null);setLink($('contact-link'),frames().length?(direction.contact_sheet||version?.contact_sheet):null);
  renderStrip();selectFrame(state.frame);applyBackground();
  $('reference-panel').hidden=!version?.reference?.image;
  if(version?.reference?.image){$('reference-image').src=localURL(version.reference.image);setLink($('reference-link'),version.reference.image);$('reference-note').textContent=version.reference.note||'角色基準，尚未等同完成動畫格。';}
  $('reference-details').replaceChildren();for(const item of version?.reference?.details||[]){const card=document.createElement('div');card.className='layer-card';const link=document.createElement('a');link.href=localURL(item.image);link.target='_blank';link.rel='noopener';const image=document.createElement('img');image.src=localURL(item.image);image.alt=item.label;image.className='checker';link.append(image);const label=document.createElement('strong');label.textContent=item.label;const note=document.createElement('p');note.textContent=item.note||'';card.append(link,label,note);$('reference-details').append(card);}
  const models=version?.models||{};$('model-note').textContent=`執行代理：${models.orchestrator||'待確認'} ｜ 產圖工具：${models.tool||'待確認'} ｜ 底層產圖模型：${models.image_model||'工具回傳未提供／尚未確認'}。${models.note||''}`;
  if(version?.artifact_kind==='GEOMETRY_GUIDE')$('model-note').textContent='本版本是本機3D模型的幾何渲染，沒有AI產圖呼叫。相機採正交投影，包含投影縮短與逐像素深度遮擋。手指與完成美術仍待產圖與審查。';
}
async function load() {
  const previousVersion=state.version;stop();$('error').hidden=true;
  state.pendingInspection=new URLSearchParams(location.hash.slice(1)).get('inspection');
  try{const [response,depthResponse]=await Promise.all([fetch('catalog.json',{cache:'no-store'}),fetch('../direction-layers.json',{cache:'no-store'})]);if(!response.ok)throw new Error(`HTTP ${response.status}`);if(!depthResponse.ok)throw new Error(`方向疊序 HTTP ${depthResponse.status}`);state.directionAuthority=await depthResponse.json();const catalog=await response.json();if(!Array.isArray(catalog.versions)||!catalog.versions.length)throw new Error('尚無實驗版本索引');state.catalog=catalog;const hash=new URLSearchParams(location.hash.slice(1));state.version=catalog.versions.some(v=>v.id===previousVersion)?previousVersion:(catalog.versions.some(v=>v.id===hash.get('version'))?hash.get('version'):catalog.versions.at(-1).id);state.direction=directions.includes(hash.get('direction'))?hash.get('direction'):state.direction;state.frame=Number(hash.get('frame'))||0;$('version').replaceChildren();for(const version of catalog.versions){const option=document.createElement('option');option.value=version.id;option.textContent=version.label;$('version').append(option);}$('version').value=state.version;render();}
  catch(error){$('error').hidden=false;$('error').textContent=`資料讀取失敗：${error.message}。請使用專案的本機啟動指令開啟，不要直接以 file:// 開啟。`;$('status').textContent='讀取失敗';}
}
$('version').addEventListener('change',()=>{stop();state.version=$('version').value;state.frame=0;render();});
$('inspection').addEventListener('change',()=>{stop();renderInspection(frames()[state.frame],false);writeLocation();});
$('play').addEventListener('click',()=>{if(state.playing){stop();}else if(canPlay()){if(currentDirection().playback_mode==='once'&&state.frame===frames().length-1)selectFrame(0);state.playing=true;$('play').textContent='暫停';schedule();}});
$('previous').addEventListener('click',()=>{stop();selectFrame((state.frame-1+frames().length)%frames().length);});
$('next').addEventListener('click',()=>{stop();selectFrame((state.frame+1)%frames().length);});
$('scrubber').addEventListener('input',()=>{stop();selectFrame(Number($('scrubber').value));});
$('speed').addEventListener('change',()=>{state.nextFrameAt=null;schedule();});$('background').addEventListener('change',applyBackground);$('refresh').addEventListener('click',load);
document.addEventListener('keydown',event=>{if($('art-view').hidden||['INPUT','SELECT','TEXTAREA'].includes(event.target.tagName))return;if(event.key==='ArrowRight'&&!$('next').disabled){event.preventDefault();$('next').click();}if(event.key==='ArrowLeft'&&!$('previous').disabled){event.preventDefault();$('previous').click();}if(event.code==='Space'&&!$('play').disabled){event.preventDefault();$('play').click();}});
window.addEventListener('hashchange',()=>{
  const hash=new URLSearchParams(location.hash.slice(1));
  if(!state.catalog||!hash.has('version'))return;
  if(!state.catalog.versions.some(v=>v.id===hash.get('version'))){state.version=null;load();return;}
  if(state.catalog.versions.some(v=>v.id===hash.get('version')))state.version=hash.get('version');
  if(directions.includes(hash.get('direction')))state.direction=hash.get('direction');
  state.frame=Number(hash.get('frame'))||0;state.pendingInspection=hash.get('inspection');
  stop();$('version').value=state.version;render();
});
load();
