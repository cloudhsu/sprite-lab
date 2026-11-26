// Existing CDP approach, scoped to the actual NW8 delivery and its source files.
import fs from 'node:fs';import path from 'node:path';
const out=process.argv[2];if(fs.existsSync(out))throw Error('Preserve prior QA');
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json(),page=pages.find(p=>p.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
let id=1;const pending=new Map();ws.addEventListener('message',e=>{const v=JSON.parse(e.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.j(Error(JSON.stringify(v.error))):p.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};
const result={};try{
 await call('Page.enable');await call('Runtime.enable');await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__qaErrors=[];window.addEventListener("error",e=>window.__qaErrors.push(e.message));'});
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R014-V007&direction=NW&frame=0&inspection=final'});await call('Page.reload',{ignoreCache:true});await new Promise(r=>setTimeout(r,1600));
 result.art=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw Error(m);};
  const cat=await(await fetch('catalog.json',{cache:'no-store'})).json(),v=cat.versions.find(v=>v.id==='R014-V007'),frames=v.directions.NW.frames;
  assert(get('version').value==='R014-V007','LatestdeepLink');assert(frames.length===8&&document.querySelectorAll('.frame-card').length===8,'Eight actualframes');assert(!get('play').disabled,'Playbackdisabled');
  assert(frames.map(v=>v.id).join(',')==='F01,F02,F03,F04,F05,F06,F07,F08','Phase order');assert(frames.reduce((n,f)=>n+f.duration_ms,0)===745,'Phase durations');
  let images=0;const links=new Set(),hashes=[];
  for(let index=0;index<8;index++){
   document.querySelectorAll('.frame-card')[index].click();await get('final-image').decode();assert(get('frame-name').textContent.includes(frames[index].id),'Wrongselectedphase');assert(get('final-image').naturalWidth===1254&&get('final-image').naturalHeight===1254,'Wrongfixedcell');
   const recipe=await(await fetch(get('composition-record').href)).json();assert(get('layers').children.length===recipe.layers.length,'Missingretainedlayers');assert(recipe.pivot[0]===627&&recipe.pivot[1]===959.7679596858778,'Pivot drift');
   const bytes=await(await fetch(frames[index].image)).arrayBuffer();const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');assert(digest===recipe.final_sha256,'Wrongfinalhash');hashes.push(digest);
   for(const option of [...get('inspection').options]){get('inspection').value=option.value;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();images++;}
   for(const a of document.querySelectorAll('#source-links a,#layers a'))links.add(a.href);links.add(get('composition-record').href);
  }
  for(const href of links){const response=await fetch(href);assert(response.ok,'Brokensource '+href);}
  assert(hashes[0]===hashes[7],'Loop reuse mismatch');assert((v.directions.N?.frames||[]).length===0,'Inventedotherdirection');
  document.querySelectorAll('.frame-card')[5].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));get('scene-panel').open=true;
  for(let i=0;i<200&&get('scene-canvas').dataset.rendered!=='true';i++)await new Promise(r=>setTimeout(r,20));
  assert(get('scene-canvas').dataset.rendered==='true'&&!get('scene-canvas').dataset.error,'Actualholdguidefailed');get('scene-panel').open=false;
  document.querySelectorAll('.frame-card')[0].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
  return {version:v.id,actualFrames:8,totalDurationMs:745,formalFramesHashVerified:8,decodedInspectionImages:images,verifiedSourceLinks:links.size,explicitF08Reuse:true,fixedCanvasAndCanonicalPivot:true,actualF06HoldGuideRendered:true};
 })()`);
 result.playback=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),durations=[90,90,140,65,65,95,110,90],events=[{id:'F01',t:performance.now()}];
  const observer=new MutationObserver(()=>{const id=get('frame-name').textContent.match(/F[0-9][0-9]/)?.[0];if(id&&id!==events.at(-1).id)events.push({id,t:performance.now()});});observer.observe(get('frame-name'),{childList:true,subtree:true});
  get('play').click();await new Promise(r=>setTimeout(r,1800));get('play').click();observer.disconnect();
  if(events.length<16)throw Error('Fewerthan2actualplaybackcycles');let maxError=0;const exposures=[];
  for(let i=0;i<events.length-1;i++){const n=Number(events[i].id.slice(1))-1,next=Number(events[i+1].id.slice(1))-1;if(next!==(n+1)%8)throw Error('Playbackorder/skippedphase');const actual=events[i+1].t-events[i].t,error=actual-durations[n];maxError=Math.max(maxError,Math.abs(error));exposures.push({phase:events[i].id,expectedMs:durations[n],actualMs:+actual.toFixed(2)});}
  const cycles=[events[8].t-events[0].t,events[16].t-events[8].t].map(x=>+x.toFixed(2));
  if(cycles.some(x=>Math.abs(x-745)>40))throw Error('Cumulativeplaybackdrift '+cycles.join(','));
  return {observedPhaseTransitions:events.length-1,orderVerified:true,maxSchedulingDeviationMs:+maxError.toFixed(2),cycleDurationsMs:cycles,exposures,note:'DOMtimerobservationsnotengineperformance;canonicaldurationis745ms'};
 })()`);
 await evaluate("document.querySelectorAll('.frame-card')[0].click();document.getElementById('inspection').value='final';document.getElementById('inspection').dispatchEvent(new Event('change'));");
 const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'NW-eight-desktop.png'),Buffer.from(shot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await new Promise(r=>setTimeout(r,120));result.mobileNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileNoOverflow)throw Error('Mobileoverflow');
 const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'NW-eight-mobile.png'),Buffer.from(mobile.data,'base64'));
 result.errors=await evaluate('window.__qaErrors||[]');if(result.errors.length)throw Error('Runtimeerrors');result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
