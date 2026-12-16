import {createLegacyPlayer,renderReferenceGallery} from './review-history.js';
const $=id=>document.getElementById(id),imageCache=new Map(),drafts=new Map(),selections=new Map();
const labels={ACCEPTED:'✓ 作者接受',REJECTED:'× 作者不接受',REJECTED_METHOD:'× 此方法不採用',PREFERRED:'★ 作者較偏好｜尚未確認接受',NOT_REVIEWED:'• 作者尚未驗收',REFERENCE_ONLY:'來源參照',DECIDED:'已有作者回饋',ARCHIVED:'歷史保留',REFERENCE:'外部參考',PENDING:'• 等待作者驗收',INVALID:'執行無效｜封包不符',DIAGNOSTIC:'部位診斷｜非驗收'};
const aliases={'front-method-comparison':'R006','reference-trial':'R004','native-drawing':'R002-R003','pixel-references':'references'};
let catalog,state,serial=0,displayed=[],legacy=null,legacyLoading=null,galleryReady=false,galleryLoading=null,readyForFeedback=false,committedView=null;
const text=(tag,value,cls)=>{const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;};
const isRejected=s=>s==='REJECTED'||s==='REJECTED_METHOD';
const isRaw=a=>a.kind==='raw'||a.kind==='raw-crop';
function badge(status,label){return text('span',label||labels[status]||'尚未驗收','badge '+(status==='ACCEPTED'?'accepted':isRejected(status)?'rejected':''));}
function caseNow(){return catalog.cases.find(c=>c.id===state.id)||catalog.cases[0];}
function panelsNow(){const c=caseNow();return c.choices.find(v=>v.id===state.variant)?.panels||c.panels;}
function draftKey(){return [state.id,state.variant,state.stage].join('|');}
function readState(){const raw=location.hash.slice(1),p=new URLSearchParams(raw),id=aliases[raw]||p.get('experiment')||'baseline',c=catalog.cases.find(c=>c.id===id)||catalog.cases[0];return {id:c.id,variant:c.choices.find(v=>v.id===p.get('variant'))?.id||c.choices[0]?.id||'',stage:['base','shading','final'].includes(p.get('stage'))?p.get('stage'):'final',zoom:['1','2','4','8','12'].includes(p.get('zoom'))?Number(p.get('zoom')):2,bg:['light','dark','checker'].includes(p.get('bg'))?p.get('bg'):'light',guides:p.get('guides')==='1'};}
function writeHash(push=false){const p=new URLSearchParams({experiment:state.id});if(state.variant)p.set('variant',state.variant);if(state.stage!=='final')p.set('stage',state.stage);if(state.zoom!==2)p.set('zoom',state.zoom);if(state.bg!=='light')p.set('bg',state.bg);if(state.guides)p.set('guides','1');const url=location.pathname+location.search+'#'+p;history[push?'pushState':'replaceState'](null,'',url);}
function saveDraft(){if(state)drafts.set(draftKey(),$('feedback-text').value);}
async function selectCase(id,push=true){saveDraft();selections.set(state.id,{variant:state.variant,stage:state.stage});const c=catalog.cases.find(c=>c.id===id);if(!c)return;document.querySelector('.history-nav').open=c.group==='history';const previous=selections.get(id);state={...state,id,variant:previous?.variant||c.choices[0]?.id||'',stage:previous?.stage||'final'};writeHash(push);await render();}
function loadImage(path){if(!imageCache.has(path))imageCache.set(path,new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>{imageCache.delete(path);reject(Error('無法載入研究圖：'+path));};im.src=path;}));return imageCache.get(path);}
function fillBackground(ctx,w,h,bg){ctx.fillStyle=bg==='dark'?'#252b3a':'#eee9df';ctx.fillRect(0,0,w,h);if(bg==='checker'){const tile=Math.max(8,Math.round(Math.min(w,h)/16));for(let y=0;y<h;y+=tile)for(let x=0;x<w;x+=tile){ctx.fillStyle=(Math.floor(x/tile)+Math.floor(y/tile))%2?'#dce1db':'#eef0ec';ctx.fillRect(x,y,tile,tile);}}}
function addLinks(container,links){for(const [name,path]of Object.entries(links||{})){const a=text('a',name);a.href=path;a.target='_blank';a.rel='noopener';container.append(a);}}
function buildNavigation(){for(const id of ['case-nav','history-nav'])$(id).replaceChildren();for(const c of catalog.cases){const button=document.createElement('button');button.type='button';button.dataset.case=c.id;button.append(text('span',c.id==='baseline'?'CURRENT':c.id,'nav-id'),text('span',c.title.includes('｜')?c.title.split('｜').slice(1).join('｜'):c.title,'nav-title'),text('span',c.status==='ACCEPTED'?'✓ 目前採用':c.status==='REJECTED'?'× 不採用':c.status==='DECIDED'?'比較與回饋':c.status==='PENDING'?'等待作者驗收':c.status==='INVALID'?'封包偏差／失敗':c.status==='DIAGNOSTIC'?'來源與縮格診斷':'歷史／參考','nav-state'));button.onclick=()=>selectCase(c.id);$(c.group==='history'?'history-nav':'case-nav').append(button);}}

async function renderPanels(c,token){
  const panels=panelsNow(),stageNames={base:'色塊起形',shading:'明暗色群',final:'最終圖'},rows=[],loaded=[];
  for(const asset of panels){
    const path=asset.stages?.[state.stage]||asset.path,im=await loadImage(path);if(token!==serial)return;
    const article=document.createElement('article');article.className='art-card';article.dataset.asset=asset.sha256;const header=text('div','','art-card-header');header.append(text('h2',asset.title));
    const isProcess=asset.stages&&state.stage!=='final';header.append(badge(isProcess?(isRejected(asset.owner_status)?'REJECTED_METHOD':'NOT_REVIEWED'):asset.owner_status,isProcess?'過程稿｜'+(isRejected(asset.owner_status)?'此路線不採用':'未單獨驗收'):null));
    const frame=text('div','','art-frame '+state.bg),canvas=document.createElement('canvas');canvas.width=im.naturalWidth;canvas.height=im.naturalHeight;canvas.setAttribute('role','img');canvas.setAttribute('aria-label',asset.title+'／'+(isProcess?stageNames[state.stage]:c.id==='R010'?'診斷裁切':'最終圖'));canvas.style.imageRendering=isRaw(asset)?'auto':'pixelated';frame.append(canvas);
    const caption=text('div','','art-caption'),dimensions=text('div','','asset-dims'),size=text('span',im.naturalWidth+'×'+im.naturalHeight+(asset.kind==='raw-crop'?' 原圖局部':asset.kind==='crop'?' BOX局部':isRaw(asset)?' 原圖':' 像素畫布')),original=text('a','開啟這張圖');original.href=path;original.target='_blank';original.rel='noopener';dimensions.append(size,original);caption.append(dimensions);
    const scaleInfo=text('span','','actual-scale');caption.append(scaleInfo);
    if(asset.note)caption.append(text('p',asset.note,'asset-note'));
    if(isProcess)caption.append(text('p','此處是製作過程，不是另一張已驗收成品。','asset-note'));
    if(state.stage!=='final'&&!asset.stages)caption.append(text('p','比較基準保持同一張；只切換重畫稿的階段。','asset-note'));
    article.append(header,frame,caption);
    if(Object.keys(asset.links||{}).length){const details=document.createElement('details');details.className='art-source-details';details.append(text('summary','查看來源與保留圖層'));const links=document.createElement('div');addLinks(links,asset.links);details.append(links);article.append(details);}
    rows.push(article);loaded.push({asset,path,im,canvas,frame,scaleInfo,isProcess});
  }
  if(token!==serial)return;$('comparison').replaceChildren(...rows);$('comparison').classList.toggle('wide',state.zoom>=4);displayed=loaded;
  for(const v of loaded){const available=Math.max(120,v.frame.clientWidth-28);const ctx=v.canvas.getContext('2d');fillBackground(ctx,v.canvas.width,v.canvas.height,state.bg);ctx.imageSmoothingEnabled=false;ctx.drawImage(v.im,0,0);
    if(isRaw(v.asset)){const crop=v.asset.kind==='raw-crop',factor=crop?Math.min(1,available/v.canvas.width):Math.min(256/v.canvas.width,256/v.canvas.height,available/v.canvas.width);v.canvas.style.width=Math.round(v.canvas.width*factor)+'px';v.canvas.style.height=Math.round(v.canvas.height*factor)+'px';v.actualDisplay=crop&&factor===1?'原圖局部 1×':'原圖縮覽（'+Math.round(v.canvas.width*factor)+'×'+Math.round(v.canvas.height*factor)+'）';v.scaleInfo.textContent=crop?'原圖裁切以1×顯示，寬度不足時縮覽；沒有跨圖幾何對齊。':'原圖縮覽；未把它當成128格原生像素圖。';}
    else{const scale=Math.max(1,Math.min(state.zoom,Math.floor(available/v.canvas.width)));v.actualDisplay=scale+'×';v.canvas.style.width=v.canvas.width*scale+'px';v.canvas.style.height=v.canvas.height*scale+'px';v.scaleInfo.textContent='實際顯示 '+scale+'×'+(scale!==state.zoom?'（依可用寬度）':'')+(v.isProcess?' · '+stageNames[state.stage]:'');if(state.guides&&c.id!=='R002-R003'&&c.id!=='R010'&&v.canvas.width===128&&v.canvas.height===128){ctx.strokeStyle='#598b79';ctx.beginPath();ctx.moveTo(0,116.5);ctx.lineTo(128,116.5);ctx.stroke();ctx.fillStyle='#df8274';ctx.fillRect(63,114,3,5);}}
  }
}

async function render(){
  const token=++serial,c=caseNow();readyForFeedback=false;committedView=null;$('copy-feedback').disabled=true;displayed=[];$('comparison').replaceChildren(text('p','正在載入這輪比較…','muted'));$('load-error').hidden=true;if(legacy&&c.id!=='R001')legacy.pause();
  for(const button of document.querySelectorAll('[data-case]')){const active=button.dataset.case===state.id;if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');}
  if(c.group==='history')document.querySelector('.history-nav').open=true;
  $('case-id').textContent=c.id==='baseline'?'目前基準':c.id;$('case-state').replaceWith(Object.assign(badge(c.status),{id:'case-state'}));$('case-title').textContent=c.title;$('case-question').textContent=c.question;$('case-change').textContent=c.change;
  $('case-fixed').replaceChildren(...c.fixed.map(v=>text('li',v)));$('case-flow').replaceChildren(...c.flow.map(v=>{const li=document.createElement('li');li.append(text('span',v));return li;}));$('case-conclusion').textContent=c.summary;
  $('variant-label').hidden=!c.choices.length;$('variant').replaceChildren(...c.choices.map(v=>{const option=text('option',v.label);option.value=v.id;return option;}));$('variant').value=state.variant;
  const hasStages=panelsNow().some(a=>a.stages);$('stage-label').hidden=!hasStages;$('stage').value=state.stage;$('zoom').value=state.zoom;$('background').value=state.bg;$('guides').checked=state.guides;$('guides').disabled=c.id==='references'||c.id==='R002-R003'||c.id==='R010';
  const history=c.id==='R001',references=c.id==='references';$('comparison').hidden=history||references;$('legacy-player').hidden=!history;$('reference-gallery').hidden=!references;$('comparison-controls').hidden=references;
  $('case-notes').replaceChildren(...c.notes.map(n=>text('p',n)));$('trace-links').replaceChildren();const latest=catalog.owner_decision_sources?.at(-1)?.path;addLinks($('trace-links'),{...c.links,'作者最新回饋':latest?'../'+latest.replace(/^sprite-pixel-lab\//,''):'../research/reviews/OWNER-20261215-02/decision.json','樣式與採用範圍':'../STYLE_TARGET.md'});
  $('feedback-text').value=drafts.get(draftKey())||'';$('copy-status').textContent='';
  if(history){displayed=[];if(!legacy)legacy=await(legacyLoading??=createLegacyPlayer($('legacy-player')));if(token!==serial)return;legacy.setPresentation(state);$('display-note').textContent='歷史播放沿用原8格與非等速745ms時間表；地面／pivot只是名義參考。';}
  else if(references){displayed=[];if(!galleryReady){await(galleryLoading??=renderReferenceGallery($('reference-gallery')));galleryReady=true;}if(token!==serial)return;$('display-note').textContent='外部官方圖片可能需要網路；這些不是本Lab的成品。';}
  else{await renderPanels(c,token);if(token!==serial)return;$('display-note').textContent=c.id==='R010'?'部位裁切只供診斷；BOX局部按實際像素及整數倍率顯示。建議選4×，完整人物的驗收不自動延伸到局部圖。':'原圖只縮覽；128²像素稿以整數倍率顯示。地面線只作檢查，不寫入成品。';}
  if(token!==serial)return;
  committedView={id:c.id,title:c.title,variantLabel:c.choices.find(v=>v.id===state.variant)?.label||'預設比較',stage:state.stage,zoom:state.zoom,bg:state.bg,guides:state.guides&&c.id!=='R010',assets:displayed.map(v=>({title:v.asset.title,path:v.path,actualDisplay:v.actualDisplay}))};readyForFeedback=true;$('copy-feedback').disabled=false;
  document.title=c.title+'｜Sprite Pixel Lab';writeHash();
}
async function update(change){saveDraft();state={...state,...change};writeHash();await safeRender();}
async function safeRender(){try{await render();}catch(error){$('load-error').hidden=false;$('load-error').textContent=String(error);throw error;}}
function captureFeedback(){
  if(!readyForFeedback||!committedView)throw Error('比較尚未完成載入，請稍後再複製。');
  const snapshot=structuredClone(committedView);snapshot.comment=$('feedback-text').value.trim();
  if(snapshot.id==='R001'){legacy.pause();const view=legacy.reviewState();snapshot.legacyFrame=view.frame;snapshot.assets=view.assets;}
  return snapshot;
}
async function feedbackReport(snapshot=captureFeedback()){
  const lines=['Sprite Pixel Lab 實驗回饋','實驗：'+snapshot.id+'｜'+snapshot.title,'比較：'+snapshot.variantLabel,'階段：'+snapshot.stage,'選擇倍率：'+snapshot.zoom+'×（像素稿）','畫面：'+snapshot.bg+'／名義錨點'+(snapshot.guides?'顯示':'隱藏')];
  for(const v of snapshot.assets){const data=await(await fetch(v.path)).arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',data))].map(x=>x.toString(16).padStart(2,'0')).join('');lines.push('- '+v.title+'：'+v.path,'  實際顯示：'+v.actualDisplay,'  SHA256：'+hash);}
  if(snapshot.legacyFrame!==undefined)lines.push('歷史動畫格：F'+String(snapshot.legacyFrame+1).padStart(2,'0'));
  lines.push('','我的實際判斷：',snapshot.comment||'（尚未填寫，請在回覆時補上）');return lines.join('\n');
}
$('copy-feedback').onclick=async()=>{const button=$('copy-feedback');let snapshot;try{snapshot=captureFeedback();}catch(error){$('copy-status').textContent=error.message;return;}button.disabled=true;try{const report=await feedbackReport(snapshot);try{await navigator.clipboard.writeText(report);$('copy-status').textContent='已複製'+snapshot.id+'的比較，貼回對話即可。';}catch{let box=document.getElementById('manual-copy');if(!box){box=document.createElement('textarea');box.id='manual-copy';box.readOnly=true;box.setAttribute('aria-label','手動複製比較回饋');document.querySelector('.feedback').append(box);}box.value=report;box.select();$('copy-status').textContent='已顯示文字，請手動複製。';}}finally{button.disabled=!readyForFeedback;}};
document.querySelector('.skip').onclick=e=>{e.preventDefault();$('main').focus();$('main').scrollIntoView();};
$('variant').onchange=()=>update({variant:$('variant').value});$('stage').onchange=()=>update({stage:$('stage').value});$('zoom').onchange=()=>update({zoom:Number($('zoom').value)});$('background').onchange=()=>update({bg:$('background').value});$('guides').onchange=()=>update({guides:$('guides').checked});
let resizeTimer;window.addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>safeRender(),100);});window.addEventListener('hashchange',()=>{if(location.hash==='#main')return;saveDraft();state=readState();safeRender();});
try{catalog=await(await fetch('experiment-catalog.json')).json();state=readState();buildNavigation();await safeRender();window.spriteReviewApp={catalog,get state(){return {...state};},selectCase,update,render:safeRender,feedbackReport,get legacy(){return legacy;},get displayed(){return displayed.map(v=>({title:v.asset.title,path:v.path,status:v.asset.owner_status}));}};}
catch(error){$('load-error').hidden=false;$('load-error').textContent='頁面未完成載入：'+String(error);}
