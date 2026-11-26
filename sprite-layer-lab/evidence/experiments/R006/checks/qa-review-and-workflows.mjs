// Bounded real-browser verification of disposition, links and Markdown-derived HTML.
import fs from 'node:fs';
import path from 'node:path';
const out=process.argv[2];if(fs.existsSync(out))throw new Error('Preserve existing QA output');
const pages=await(await fetch('http://127.0.0.1:9228/json/list',{signal:AbortSignal.timeout(5000)})).json();
const page=pages.find(p=>p.type==='page');if(!page)throw new Error('Owned QA page unavailable');
const socket=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{socket.addEventListener('open',r,{once:true});socket.addEventListener('error',j,{once:true});});
let id=1;const pending=new Map();socket.addEventListener('message',e=>{const v=JSON.parse(e.data);if(pending.has(v.id)){const p=pending.get(v.id);pending.delete(v.id);v.error?p.reject(Error(JSON.stringify(v.error))):p.resolve(v.result);}});
const call=(method,params={})=>new Promise((resolve,reject)=>{const n=id++;pending.set(n,{resolve,reject});socket.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};
const wait=ms=>new Promise(r=>setTimeout(r,ms));const result={};
try{
 await call('Page.enable');await call('Runtime.enable');
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1000,deviceScaleFactor:1,mobile:false});
 await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__qaErrors=[];window.addEventListener("error",e=>window.__qaErrors.push(e.message));'});
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R005-V004&direction=NW&frame=1&inspection=left-after'});
 await call('Page.reload',{ignoreCache:true});await wait(1400);
 result.art=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(v,m)=>{if(!v)throw Error(m);};
  assert(get('version').value==='R005-V004','Version deep link');assert(get('frame-name').textContent.includes('F05'),'F05 deep link');
  assert(get('inspection').value==='left-after','Inspection deep link ignored');await get('final-image').decode();
  assert(get('final-image').src.endsWith('/left-after.png'),'Wrong after image');assert(get('layers').children.length===3,'Three retained repair layers');
  assert(get('status').textContent.includes('使用者已否定'),'V004 rejection not shown');assert(get('readiness-note').textContent.includes('沒有通過'),'Readiness block missing');
  assert(get('play').disabled,'Two non-adjacent keyframes must not animate');
  let decoded=0;const links=new Set();
  for(const v of ['R005-V004','R006-A-V001','R006-B-V001']){
   get('version').value=v;get('version').dispatchEvent(new Event('change'));
   for(const card of [...document.querySelectorAll('.frame-card')]){
    card.click();assert(get('play').disabled,'Non-sequence playback');
    for(const mode of [...get('inspection').options]){get('inspection').value=mode.value;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth>0,'Image missing');decoded++;}
    for(const a of document.querySelectorAll('#source-links a,#layers a'))links.add(a.href);
    if(v.startsWith('R006'))assert(get('frame-detail').textContent.includes('使用者否決'),'AB rejection absent');
   }
  }
  for(const href of links){const r=await fetch(href);assert(r.ok,'Broken source '+href);}
  document.querySelector('[data-direction="N"]').click();assert(document.querySelectorAll('.frame-card').length===0,'Fake N frames');
  document.querySelector('[data-direction="NW"]').click();
  get('version').value='R004-G3D-V05';get('version').dispatchEvent(new Event('change'));document.querySelector('[data-direction="E"]').click();
  get('inspection').value='lineart';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth===512,'3D lineart missing');
  for(let i=0;i<150&&get('scene-canvas').dataset.direction!=='E';i++)await new Promise(r=>setTimeout(r,20));
  assert(get('scene-canvas').dataset.rendered==='true','WebGL guide no longer renders');
  get('version').value='R002-FP02';get('version').dispatchEvent(new Event('change'));document.querySelector('[data-direction="NW"]').click();get('inspection').value='unoccluded';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').src.endsWith('-unoccluded.png'),'Old second version xray lost');
  return {decodedImages:decoded,verifiedLocalLinks:links.size,deepLinkAndRejections:true,noFakeDirectionFrames:true,guideLineartAndWebGL:true,oldSecondVersionXray:true};
 })()`);
 result.workflows=await evaluate(`(async()=>{
  const assert=(v,m)=>{if(!v)throw Error(m);};document.querySelector('[data-lab-view="workflow"]').click();
  for(let i=0;i<150&&!document.getElementById('method-R006-audit');i++)await new Promise(r=>setTimeout(r,20));
  assert(document.getElementById('art-view').hidden,'Art not hidden');assert(!document.getElementById('workflow-view').hidden,'Workflow tab failed');
  assert(document.getElementById('method-R006-audit'),'Astra audit missing');assert(document.getElementById('method-R006-recovery'),'Recovery flow missing');
  const sections=document.querySelectorAll('.method-card'),charts=document.querySelectorAll('svg.flowchart');assert(sections.length>=12&&charts.length>=8,'Method records/charts incomplete');
  const md=[...document.querySelectorAll('.method-kicker a')];for(const a of md){const r=await fetch(a.href);assert(r.ok,'Missing source Markdown '+a.href);}
  const imgs=[...document.querySelectorAll('#workflow-content img')];await Promise.all(imgs.map(i=>i.decode()));assert(imgs.some(i=>i.src.includes('R005-DOC-WORKFLOW-A01')),'Generated explanation diagram missing');
  const standalone=await fetch('workflows.html');assert(standalone.ok,'Standalone HTML unavailable');
  assert(document.documentElement.scrollWidth<=innerWidth+1,'Desktop report overflow');
  return {sections:sections.length,flowcharts:charts.length,sourceMarkdownLinks:md.length,generatedIllustration:true,standaloneHTML:true};
 })()`);
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await wait(150);
 result.mobileWorkflows=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileWorkflows)throw Error('Mobile workflow overflow');
 await evaluate("document.getElementById('method-R006-audit').scrollIntoView()");
 const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(path.dirname(out),'review-audit-mobile.png'),Buffer.from(shot.data,'base64'));
 await evaluate("document.querySelector('[data-lab-view=art]').click()");await wait(100);
 result.mobileArt=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileArt)throw Error('Mobile art overflow');
 result.runtimeErrors=await evaluate('window.__qaErrors||[]');if(result.runtimeErrors.length)throw Error('Browser runtime errors');
 result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}
finally{socket.close();}
