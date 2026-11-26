import fs from 'node:fs';
const out='evidence/amendments/R016-A002/browser-check.json';
if(fs.existsSync(out))throw Error('Preserve earlier result');
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json(),page=pages.find(x=>x.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let id=1;const pending=new Map();ws.addEventListener('message',e=>{const v=JSON.parse(e.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.j(Error(JSON.stringify(v.error))):p.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};
const result={scope:'Right preview UI;not image generation or new art acceptance'};
try{
 await call('Page.enable');await call('Runtime.enable');
 await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__previewErrors=[];window.addEventListener("error",e=>window.__previewErrors.push(e.message));window.addEventListener("unhandledrejection",e=>window.__previewErrors.push(String(e.reason)));'});
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R016-V002&direction=NE&frame=2&inspection=final'});await call('Page.reload',{ignoreCache:true});await new Promise(r=>setTimeout(r,1200));
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 result.checks=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw Error(m);};
  const wait=async test=>{for(let i=0;i<300;i++){if(test())return;await new Promise(r=>setTimeout(r,20));}throw Error('Preview timeout');};
  const canvas=get('composite-xray-canvas');
  await wait(()=>canvas.dataset.state==='ready');
  assert(get('composite-opacity').value==='50'&&get('composite-opacity-value').value==='50%','Default50%');
  assert(get('composite-xray').checked&&!canvas.hidden&&get('final-image').hidden,'Real layer xray');
  assert(getComputedStyle(get('animated-image')).opacity==='1','Left unchanged');
  const cat=await(await fetch('catalog.json',{cache:'no-store'})).json(),version=cat.versions.find(x=>x.id==='R016-V002');
  const observed=[];
  for(const d of ['N','NE','E','SE','S','SW','W','NW']){
   const frame=d==='NW'?4:2;location.hash='version=R016-V002&direction='+d+'&frame='+frame+'&inspection=final';
   const target=version.directions[d].frames[frame];
   await wait(()=>canvas.dataset.state==='ready'&&canvas.dataset.frame==='R016-V002-'+d+'-'+target.id);
   const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
   let semi=0,overlap=0;for(let i=3;i<pixels.length;i+=4){if(pixels[i]>0&&pixels[i]<255)semi++;if(pixels[i]>128&&pixels[i]<255)overlap++;}
   assert(semi>1000&&overlap>100,'Semitransparent actual layer overlap '+d);
   assert(new URL(get('animated-image').src).pathname===new URL(target.image,location.href).pathname,'Left selected actual frame');
   observed.push({direction:d,frame:target.id,layers:Number(canvas.dataset.layers),semiTransparentPixels:semi,overlappingLayerPixels:overlap});
  }
  location.hash='version=R016-V002&direction=NW&frame=4&inspection=final';await wait(()=>canvas.dataset.state==='ready'&&canvas.dataset.frame==='R016-V002-NW-F05');
  const original=get('download').href;get('composite-opaque').click();
  assert(canvas.hidden&&!get('final-image').hidden&&getComputedStyle(get('final-image')).opacity==='1','100% exact final image');
  assert(get('download').href===original,'Original download retained');
  const alpha=get('composite-opacity');alpha.value='30';alpha.dispatchEvent(new Event('input'));await wait(()=>canvas.dataset.state==='ready'&&canvas.dataset.opacity==='0.3');
  get('composite-xray').checked=false;get('composite-xray').dispatchEvent(new Event('change'));
  assert(canvas.hidden&&!get('final-image').hidden&&getComputedStyle(get('final-image')).opacity==='0.3','Flat-opacity mode');
  const inspection=get('inspection');inspection.value=[...inspection.options].find(x=>x.value!=='final').value;inspection.dispatchEvent(new Event('change'));await get('final-image').decode();
  assert(getComputedStyle(get('final-image')).opacity==='1'&&alpha.disabled&&canvas.hidden,'Diagnostic stays unmodified');
  inspection.value='final';inspection.dispatchEvent(new Event('change'));get('composite-xray').checked=true;get('composite-xray').dispatchEvent(new Event('change'));alpha.value='50';alpha.dispatchEvent(new Event('input'));
  document.querySelectorAll('.frame-card')[0].click();document.querySelectorAll('.frame-card')[5].click();document.querySelectorAll('.frame-card')[2].click();
  await wait(()=>canvas.dataset.state==='ready'&&canvas.dataset.frame==='R016-V002-NW-F03');
  get('play').click();await new Promise(r=>setTimeout(r,1700));get('play').click();
  await wait(()=>canvas.dataset.state==='ready');assert(get('frame-name').textContent.includes(canvas.dataset.frame.split('-').at(-1)),'No stale async frame after playback');
  return {defaultOpacity:0.5,directions:observed,restoreOpaque:true,flatOpacity:true,diagnosticsOpaque:true,originalLinkRetained:true,rapidFrameSelection:true,playbackWithXray:true};
 })()`);
 const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync('evidence/amendments/R016-A002/desktop.png',Buffer.from(shot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});result.mobileNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileNoOverflow)throw Error('Mobile overflow');
 result.errors=await evaluate('window.__previewErrors||[]');if(result.errors.length)throw Error('JS errors');result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
