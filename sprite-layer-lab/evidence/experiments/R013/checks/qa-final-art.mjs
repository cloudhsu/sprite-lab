// Real browser: actual R013 art, retained layers, new articulated mesh and report.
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
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R013-V003&direction=NW&frame=0&inspection=final'});await call('Page.reload',{ignoreCache:true});await new Promise(r=>setTimeout(r,1500));
 result.art=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw Error(m);};
  assert(get('version').value==='R013-V003','New version deep link');assert(get('frame-name').textContent.includes('F05'),'Actual F05 phase');assert(document.querySelectorAll('.frame-card').length===1,'Only one real frame');assert(get('play').disabled,'Single frame must not animate');
  assert(get('layers').children.length===6,'Six actual retained layers');assert(get('status').textContent.includes('試產'),'Trial disposition missing');assert(!get('scene-panel').open,'Art should be visible before optional3D');
  const links=new Set();let decoded=0;
  for(const option of [...get('inspection').options]){get('inspection').value=option.value;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth>0,'Missing image '+option.value);decoded++;}
  for(const a of document.querySelectorAll('#source-links a,#layers a'))links.add(a.href);links.add(get('composition-record').href);
  for(const href of links){const r=await fetch(href);assert(r.ok,'Brokensource '+href);}
  get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth===1254,'Final dimensions');
  get('scene-panel').open=true;for(let i=0;i<200&&get('scene-canvas').dataset.version!=='R013-V003';i++)await new Promise(r=>setTimeout(r,20));
  assert(get('scene-canvas').dataset.rendered==='true'&&!get('scene-canvas').dataset.error,'Newfoot WebGL failed');
  const before=get('scene-canvas').toDataURL();get('scene-canvas').focus();get('scene-canvas').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));assert(get('scene-canvas').toDataURL()!==before,'Newfootmodel orbit failed');get('scene-reset').click();get('scene-panel').open=false;
  const select=get('version');select.value='R013-V001';select.dispatchEvent(new Event('change'));assert(get('layers').children.length===5,'First actual new trial lost');
  select.value='R013-V003';select.dispatchEvent(new Event('change'));document.querySelector('[data-direction="N"]').click();assert(document.querySelectorAll('.frame-card').length===0,'Invented N images');document.querySelector('[data-direction="NW"]').click();
  return {actualNewVersion:true,oneF05Frame:true,layerCount:6,decodedStageImages:decoded,verifiedSourceLinks:links.size,articulated3DRenderAndOrbit:true,noFakeDirections:true};
 })()`);
 const screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'new-image-desktop.png'),Buffer.from(screenshot.data,'base64'));
 result.docs=await evaluate(`(async()=>{const assert=(x,m)=>{if(!x)throw Error(m);};document.querySelector('[data-lab-view="workflow"]').click();for(let i=0;i<150&&!document.getElementById('method-R013-statistics');i++)await new Promise(r=>setTimeout(r,20));assert(document.getElementById('method-R013'),'Actualworkflow missing');assert(document.getElementById('method-R013-statistics')&&document.getElementById('method-R013-assessment'),'Stats/assessment missing');
  const sections=[...document.querySelectorAll('[id^="method-R013"]')];let links=0;for(const sec of sections)for(const a of sec.querySelectorAll('a[href]')){if(a.hash&&a.origin===location.origin&&a.pathname===location.pathname)continue;const r=await fetch(a.href);assert(r.ok,'Broken R013 report link '+a.href);links++;}
  return {R013sections:sections.length,localLinksChecked:links,totalFlowcharts:document.querySelectorAll('svg.flowchart').length};})()`);
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await new Promise(r=>setTimeout(r,100));result.mobileDocsNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileDocsNoOverflow)throw Error('Mobile docs overflow');
 await evaluate("document.querySelector('[data-lab-view=art]').click();document.getElementById('inspection').value='base-shoes';document.getElementById('inspection').dispatchEvent(new Event('change'));");await new Promise(r=>setTimeout(r,100));result.mobileArtNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileArtNoOverflow)throw Error('Mobile art overflow');
 const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'new-image-mobile.png'),Buffer.from(mobile.data,'base64'));
 result.errors=await evaluate('window.__qaErrors||[]');if(result.errors.length)throw Error('Runtime errors');result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
