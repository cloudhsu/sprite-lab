// Reuse R014's CDP checks, parameterized over actual published direction entries.
import fs from 'node:fs';import path from 'node:path';
const [version,dirs,out]=process.argv.slice(2);if(!version||!dirs||!out||fs.existsSync(out))throw Error('Need version,comma-directions,new output');
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json(),page=pages.find(p=>p.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
let id=1;const pending=new Map();ws.addEventListener('message',e=>{const v=JSON.parse(e.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.j(Error(JSON.stringify(v.error))):p.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};
const result={version,createdAt:new Date().toISOString(),directions:{},limits:'Browser/runtime artifact checks;not anatomical acceptance.'};
try{
 await call('Page.enable');await call('Runtime.enable');await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__qaErrors=[];window.addEventListener("error",e=>window.__qaErrors.push(e.message));'});
 await call('Page.navigate',{url:`http://127.0.0.1:8765/viewer/#version=${encodeURIComponent(version)}&direction=${dirs.split(',')[0]}&frame=0&inspection=final`});await call('Page.reload',{ignoreCache:true});await new Promise(r=>setTimeout(r,1600));
 for(const d of dirs.split(',')){
  const row=await evaluate(`(async()=>{
   const d=${JSON.stringify(d)},version=${JSON.stringify(version)},get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw Error(m);};
   location.hash='version='+version+'&direction='+d+'&frame=0&inspection=final';await new Promise(r=>setTimeout(r,250));
   const cat=await(await fetch('catalog.json',{cache:'no-store'})).json(),v=cat.versions.find(v=>v.id===version),frames=v.directions[d].frames;
   assert(get('version').value===version,'Deep link');assert(frames.length===8&&document.querySelectorAll('.frame-card').length===8,'Eight actual frames');assert(!get('play').disabled,'Playback disabled');
   assert(frames.map(f=>f.id).join(',')==='F01,F02,F03,F04,F05,F06,F07,F08','Phase order');assert(frames.reduce((s,f)=>s+f.duration_ms,0)===745,'Phase timing');
   let inspections=0;const links=new Set(),hashes=[];
   for(let i=0;i<8;i++){
    document.querySelectorAll('.frame-card')[i].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('frame-name').textContent.includes(frames[i].id),'Selected phase');assert(get('final-image').naturalWidth===1254&&get('final-image').naturalHeight===1254,'Fixed canvas');
    const recipe=await(await fetch(get('composition-record').href)).json();assert(get('layers').children.length===recipe.layers.length,'Retained layers');assert(recipe.pivot[0]===627&&recipe.pivot[1]===959.7679596858778,'Canonical pivot');
    const bytes=await(await fetch(frames[i].image)).arrayBuffer();const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');assert(digest===recipe.final_sha256,'Final hash');hashes.push(digest);
    for(const option of [...get('inspection').options]){get('inspection').value=option.value;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();inspections++;}
    for(const a of document.querySelectorAll('#source-links a,#layers a'))links.add(a.href);links.add(get('composition-record').href);
   }
   for(const href of links){const response=await fetch(href);assert(response.ok,'Missing source '+href);}
   assert(hashes[0]===hashes[7],'Explicit F08 reuse');document.querySelectorAll('.frame-card')[5].click();get('scene-panel').open=true;await new Promise(r=>setTimeout(r,280));assert(get('scene-canvas').dataset.rendered==='true'&&!get('scene-canvas').dataset.error,'Actual scene geometry');get('scene-panel').open=false;
   document.querySelectorAll('.frame-card')[0].click();get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();
   const durations=[90,90,140,65,65,95,110,90],events=[{id:'F01',t:performance.now()}];const observer=new MutationObserver(()=>{const id=get('frame-name').textContent.match(/F[0-9][0-9]/)?.[0];if(id&&id!==events.at(-1).id)events.push({id,t:performance.now()});});observer.observe(get('frame-name'),{childList:true,subtree:true});get('play').click();await new Promise(r=>setTimeout(r,1800));get('play').click();observer.disconnect();assert(events.length>=17,'Two actual playback cycles');
   for(let i=0;i<events.length-1;i++)assert(Number(events[i+1].id.slice(1))-1===(Number(events[i].id.slice(1)))%8,'No skipped phase');const cycles=[events[8].t-events[0].t,events[16].t-events[8].t];assert(cycles.every(t=>Math.abs(t-745)<60),'Scheduling drift '+cycles);
   return {actualFrames:8,hashesVerified:8,inspectionsDecoded:inspections,linksVerified:links.size,uniqueHashes:new Set(hashes).size,canonicalPivot:true,F08Reuse:true,sceneRendered:true,cycleDurationsMs:cycles,phaseTransitions:events.length-1};
  })()`);
  result.directions[d]=row;console.log(d,JSON.stringify(row));
 }
 const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'desktop.png'),Buffer.from(shot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await new Promise(r=>setTimeout(r,160));result.mobileNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileNoOverflow)throw Error('Mobile overflow');
 result.errors=await evaluate('window.__qaErrors||[]');if(result.errors.length)throw Error('JS errors');result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
