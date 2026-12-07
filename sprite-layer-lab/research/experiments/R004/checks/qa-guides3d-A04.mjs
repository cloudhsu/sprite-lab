// Targeted rest-update UI check:3 affected phases x8 views x3 images. Full448-stage verification retained inA03.
// Debounced URL update; previous QA SHA256 e56e3be6fcd6b34a1814aa969bac18d485748a0eee072fb8abf61b20ec36605f
// Derived from existing R001 browser QA SHA256 12aa5cbbdf54b2c1b1a311258c4c615ac55bc2b94d88b64efb53f1b967dc8775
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

result.guides3d=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw new Error(m);};
  const wait=async condition=>{for(let i=0;i<200;i++){if(condition())return;await new Promise(r=>setTimeout(r,25));}throw new Error('3D mesh synchronization timed out: '+get('scene-status').textContent);};
  assert(get('version').value==='R004-G3D-V05','Latest3D variant missing');
  await wait(()=>get('scene-canvas').dataset.rendered==='true');assert(!get('scene-canvas').dataset.error,'WebGL failed');
  let loaded=0;
  for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
    document.querySelector('[data-direction="'+direction+'"]').click();
    assert(document.querySelectorAll('.frame-card').length===8,'Eight shared phases missing '+direction);
    assert(get('gif-link').href.includes('/'+direction+'-cycle.gif'),'GIF direction stale');
    for(const index of [0,6,7]){
      document.querySelectorAll('.frame-card')[index].click();
      const frame='F'+String(index+1).padStart(2,'0');
      await wait(()=>get('scene-canvas').dataset.frame===frame&&get('scene-canvas').dataset.direction===direction);
      const modes=[...get('inspection').options].map(x=>x.value).filter(x=>['final','lineart','unoccluded'].includes(x));assert(modes.length===3,'Missing line/color/depth/parts/source/xray stages');
      for(const mode of modes){get('inspection').value=mode;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth===512,'Guide image dimensions');loaded++;}
      assert(get('animated-image').src.endsWith('/color-shading.png'),'Animated image is not color guide');
    }
  }
  document.querySelectorAll('.frame-card')[2].click();
  document.querySelector('[data-direction="SE"]').click();assert(get('frame-name').textContent.includes('F03'),'Direction switch discarded phase');
  document.querySelector('[data-direction="NW"]').click();await wait(()=>get('scene-canvas').dataset.frame==='F03'&&get('scene-canvas').dataset.direction==='NW');
  const initial=get('scene-canvas').toDataURL();get('scene-canvas').focus();get('scene-canvas').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
  assert(get('scene-canvas').toDataURL()!==initial,'3D orbit did not change rendered geometry');get('scene-reset').click();
  get('scene-wire').checked=true;get('scene-wire').dispatchEvent(new Event('change'));assert(get('scene-canvas').toDataURL()!==initial,'3D mesh wireframe missing');get('scene-wire').checked=false;get('scene-wire').dispatchEvent(new Event('change'));
  const versions=get('version');versions.value='R002-FP02';versions.dispatchEvent(new Event('change'));get('inspection').value='unoccluded';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  assert(get('final-image').src.includes('R002-FP02')&&get('final-image').src.endsWith('-unoccluded.png'),'Second version perspective view lost');assert(get('scene-panel').hidden,'Old2D prototype presented as3D');
  versions.value='R004-G3D-V05';versions.dispatchEvent(new Event('change'));document.querySelector('[data-direction="NW"]').click();document.querySelectorAll('.frame-card')[2].click();get('inspection').value='lineart';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  await wait(()=>get('scene-canvas').dataset.frame==='F03'&&get('scene-canvas').dataset.version==='R004-G3D-V05');
  await wait(()=>location.hash.includes('inspection=lineart')&&location.hash.includes('direction=NW'));assert(location.hash.includes('inspection=lineart'),'Inspection deep link missing');
  assert(!(window.__qaErrors||[]).length,'Browser runtime errors');
  return {viewCount:8,framesPerView:8,guideImagesDecoded:loaded,WebGL3D:'PASS_RENDER_ORBIT_RESET_WIREFRAME',phasePreservedOnDirectionSwitch:true,oldSecondVersionXrayPreserved:true,inspectionDeepLink:true};
})()`);

const screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});
fs.writeFileSync(path.join(path.dirname(out),path.basename(out,'.json')+'-desktop.png'),Buffer.from(screenshot.data,'base64'));
await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
await new Promise(resolve=>setTimeout(resolve,200));
result.mobileNoHorizontalOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');
if(!result.mobileNoHorizontalOverflow)throw new Error('Mobile horizontal overflow');
const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});
fs.writeFileSync(path.join(path.dirname(out),path.basename(out,'.json')+'-mobile.png'),Buffer.from(mobile.data,'base64'));
fs.writeFileSync(out,JSON.stringify({status:'PASS',scope:'Actual local viewer and generated assets',timestamp:new Date().toISOString(),...result},null,2));
console.log(JSON.stringify(result));socket.close();
