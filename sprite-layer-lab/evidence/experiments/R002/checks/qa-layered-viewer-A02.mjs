// Adds actual card-containment checks after visual screenshot review; baseline SHA256 eed9e98bef5b88e17b784546307e2fcab76f251f894a8c10c4b1f8699e7376b5
// Derived from R001 QA; source SHA256 12aa5cbbdf54b2c1b1a311258c4c615ac55bc2b94d88b64efb53f1b967dc8775
// Task-scoped browser verification against the real local viewer and real assets.
import fs from 'node:fs';
import path from 'node:path';
const out=process.argv[2];
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json();
const page=pages.find(item=>item.type==='page');
if(!page)throw new Error('No owned QA browser page');
const socket=new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
let nextId=1;const pending=new Map();
socket.addEventListener('message',event=>{const value=JSON.parse(event.data);if(value.id&&pending.has(value.id)){const {resolve,reject}=pending.get(value.id);pending.delete(value.id);value.error?reject(new Error(JSON.stringify(value.error))):resolve(value.result);}});
const call=(method,params={})=>new Promise((resolve,reject)=>{const id=nextId++;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));});
const evaluate=async expression=>{const result=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw new Error(JSON.stringify(result.exceptionDetails));return result.result.value;};
await call('Page.enable');await call('Runtime.enable');
await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__qaErrors=[];window.addEventListener("error",event=>window.__qaErrors.push(event.message));'});
await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/'});
await new Promise(resolve=>setTimeout(resolve,1500));
const result=await evaluate(`(async()=>{
  const assert=(condition,label)=>{if(!condition)throw new Error(label);};
  assert(document.querySelector('#version').options.length>0,'Version options missing');
  assert(document.querySelectorAll('#directions button').length===8,'Eight direction controls missing');
  document.querySelector('[data-direction="N"]').click();
  assert(document.querySelector('[data-direction="N"]').getAttribute('aria-pressed')==='true','N selection failed');
  document.querySelector('[data-direction="NW"]').click();
  assert(document.querySelector('[data-direction="NW"]').getAttribute('aria-pressed')==='true','NW selection failed');
  const versions=document.querySelector('#version');
  if(versions.options.length>1){versions.selectedIndex=0;versions.dispatchEvent(new Event('change'));const source=document.querySelector('#final-image').src;versions.selectedIndex=versions.options.length-1;versions.dispatchEvent(new Event('change'));assert(document.querySelector('#final-image').src!==source,'Version switching failed');}
  const images=[...document.querySelectorAll('img')].filter(image=>!image.hidden&&image.getAttribute('src'));
  await Promise.all(images.map(image=>image.decode()));
  assert(images.every(image=>image.naturalWidth>0),'Image loading failed');
  const frameCount=document.querySelectorAll('.frame-card').length;
  let playback='NOT_RUN_NO_SEQUENCE';
  if(frameCount>1){
    const first=document.querySelector('#animated-image').src;
    document.querySelector('#play').click();
    assert(document.querySelector('#play').textContent==='暫停','Play control failed');
    await new Promise(resolve=>setTimeout(resolve,270));
    assert(document.querySelector('#animated-image').src!==first,'Animation did not advance to another actual frame');
    document.querySelector('#play').click();
    assert(document.querySelector('#play').textContent==='播放','Pause control failed');
    const before=document.querySelector('#frame-name').textContent;
    document.querySelector('#next').click();
    assert(document.querySelector('#frame-name').textContent!==before,'Next frame failed');
    document.querySelector('#previous').click();
    assert(document.querySelector('#frame-name').textContent===before,'Previous frame failed');
    document.querySelectorAll('.frame-card')[0].click();
    assert(document.querySelectorAll('.frame-card')[0].getAttribute('aria-pressed')==='true','Thumbnail selection failed');
    playback='PASS_PLAY_PAUSE_NEXT_PREVIOUS_THUMBNAIL';
  }else assert(document.querySelector('#play').disabled,'Incomplete sequence should not animate');
  assert(!document.querySelector('#error').textContent,'Page data error');
  assert(!(window.__qaErrors||[]).length,'Runtime errors');
  return {versionOptions:document.querySelector('#version').options.length,directions:8,frameCount,visibleImages:images.length,playback,errors:window.__qaErrors||[],desktopNoHorizontalOverflow:document.documentElement.scrollWidth<=innerWidth+1};
})()`);

result.layeredInspection=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw new Error(m);};
  assert(get('version').value==='R002-FP02','Latest variant not selected');
  const count=document.querySelectorAll('.frame-card').length;assert(count===8,'Expected eight actual frames');
  let loaded=0;
  for(let index=0;index<count;index++){
    document.querySelectorAll('.frame-card')[index].click();
    assert(document.querySelectorAll('#layers img').length===5,'Missing actual frame layers');
    assert([...document.querySelectorAll('#layers img')].every(im=>im.src.includes('/frame-layers/R002-FP02/')),'Native sources substituted for actual placed layers');
    const modes=[...get('inspection').options].map(x=>x.value);assert(modes.length===5,'Inspection stages missing');
    for(const mode of modes){get('inspection').value=mode;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth>0,'Diagnostic missing');loaded++;}
    assert(get('animated-image').src.includes('/composites/R002-FP02/'),'Animation uses a diagnostic');
  }
  get('inspection').value='lengths';get('inspection').dispatchEvent(new Event('change'));get('next').click();
  assert(get('inspection').value==='lengths'&&get('final-image').src.endsWith('-lengths.png'),'Inspection selection did not follow frame');
  document.querySelector('[data-direction="SE"]').click();
  assert(get('direction-layer-note').textContent.includes('身體 → 完整持劍右臂'),'SE layer order wrong');
  assert(get('final-image').hidden&&get('play').disabled,'SE has fabricated output');
  for(const d of ['N','NE','E','S','SW','W']){document.querySelector('[data-direction="'+d+'"]').click();assert(get('direction-layer-note').textContent.includes('尚未驗證'),'Unverified direction passed');assert(get('final-image').hidden,'Ungenerated direction has final');}
  document.querySelector('[data-direction="NW"]').click();
  assert(get('direction-layer-note').textContent.includes('完整持劍右臂／右手／劍 → 身體'),'NW layer order wrong');
  document.querySelectorAll('.frame-card')[3].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  assert(!(window.__qaErrors||[]).length,'New runtime errors');
  return {actualFrames:count,inspectionImagesLoaded:loaded,actualPlacedLayersPerFrame:5,directionOrders:'NW/SE pass; other six unverified',pendingDirectionsHaveNoFakeFrames:true};
})()`);

result.referenceImagesInsideCards=await evaluate("[...document.querySelectorAll('#reference-details .layer-card')].every(card=>{const c=card.getBoundingClientRect(),i=card.querySelector('img').getBoundingClientRect();return i.left>=c.left&&i.right<=c.right;})");
if(!result.referenceImagesInsideCards)throw new Error('Reference image overflows card');
const screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});
fs.writeFileSync(path.join(path.dirname(out),path.basename(out,'.json')+'-desktop.png'),Buffer.from(screenshot.data,'base64'));
await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
await new Promise(resolve=>setTimeout(resolve,200));
result.mobileNoHorizontalOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');
if(!result.mobileNoHorizontalOverflow)throw new Error('Mobile horizontal overflow');
result.mobileReferenceImagesInsideCards=await evaluate("[...document.querySelectorAll('#reference-details .layer-card')].every(card=>{const c=card.getBoundingClientRect(),i=card.querySelector('img').getBoundingClientRect();return i.left>=c.left&&i.right<=c.right;})");
if(!result.mobileReferenceImagesInsideCards)throw new Error('Mobile reference image overflows card');
const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});
fs.writeFileSync(path.join(path.dirname(out),path.basename(out,'.json')+'-mobile.png'),Buffer.from(mobile.data,'base64'));
fs.writeFileSync(out,JSON.stringify({status:'PASS',scope:'Actual local viewer and generated assets',timestamp:new Date().toISOString(),...result},null,2));
console.log(JSON.stringify(result));socket.close();
