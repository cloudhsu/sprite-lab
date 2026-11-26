// Real browser QA: single-frame method, real retained images and traceable links.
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
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R009-V002&direction=NW&frame=0&inspection=final'});await new Promise(r=>setTimeout(r,1500));
 result.art=await evaluate(`(async()=>{
  const get=id=>document.getElementById(id),assert=(x,m)=>{if(!x)throw Error(m);};
  assert(get('version').value==='R009-V002','Version deep link');assert(get('frame-name').textContent.includes('F05'),'ActualF05');
  assert(document.querySelectorAll('.frame-card').length===1,'One real frame');assert(get('play').disabled,'No fake animation');assert(get('layers').children.length===5,'Five real layers');assert(!get('scene-panel').open,'Art first');
  assert(document.body.textContent.includes('投影FAIL'),'Failure must be visible');
  const links=new Set();let decoded=0;for(const option of [...get('inspection').options]){get('inspection').value=option.value;get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth>0,'Missing '+option.value);decoded++;}
  for(const a of document.querySelectorAll('#source-links a,#layers a'))links.add(a.href);links.add(get('composition-record').href);for(const href of links)assert((await fetch(href)).ok,'Broken '+href);
  get('inspection').value='final';get('inspection').dispatchEvent(new Event('change'));await get('final-image').decode();assert(get('final-image').naturalWidth===1254,'Final size');
  const select=get('version');select.value='R009-V001';select.dispatchEvent(new Event('change'));assert(get('layers').children.length===5,'Prior trial lost');select.value='R009-V002';select.dispatchEvent(new Event('change'));document.querySelector('[data-direction="N"]').click();assert(document.querySelectorAll('.frame-card').length===0,'Invented N');document.querySelector('[data-direction="NW"]').click();
  return {oneRealF05:true,formalLayers:5,decodedStageImages:decoded,verifiedSourceLinks:links.size,failureVisible:true,noFakeDirections:true};
 })()`);
 const image=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'single-frame-desktop.png'),Buffer.from(image.data,'base64'));
 result.docs=await evaluate(`(async()=>{const assert=(x,m)=>{if(!x)throw Error(m);};document.querySelector('[data-lab-view="workflow"]').click();for(let i=0;i<150&&!document.getElementById('method-single-frame');i++)await new Promise(r=>setTimeout(r,20));
  assert(document.querySelector('.method-card').id==='method-single-frame','Singleframe explanation first');assert(document.querySelector('#method-single-frame svg'),'Singleframe flowchart');
  const sections=['method-single-frame','method-R009','method-R009-statistics','method-R009-assessment','method-next-64-frames'].map(id=>document.getElementById(id));assert(sections.every(Boolean),'Current method/stats/roadmap missing');let links=0,images=0;
  for(const sec of sections){for(const a of sec.querySelectorAll('a[href]')){if(a.hash&&a.pathname===location.pathname)continue;assert((await fetch(a.href)).ok,'Broken method link '+a.href);links++;}for(const im of sec.querySelectorAll('img')){await im.decode();images++;}}
  document.getElementById('method-single-frame').scrollIntoView();return {singleFrameFirst:true,currentSections:sections.length,localLinksChecked:links,decodedActualExamples:images};})()`);
 const doc=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(path.dirname(out),'single-frame-workflow-desktop.png'),Buffer.from(doc.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await new Promise(r=>setTimeout(r,100));result.mobileDocsNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileDocsNoOverflow)throw Error('Mobile docs overflow');
 await evaluate("document.querySelector('[data-lab-view=art]').click();document.getElementById('inspection').value='locked-coordinates';document.getElementById('inspection').dispatchEvent(new Event('change'));");await new Promise(r=>setTimeout(r,100));result.mobileArtNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileArtNoOverflow)throw Error('Mobile art overflow');
 const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'single-frame-mobile.png'),Buffer.from(mobile.data,'base64'));
 result.errors=await evaluate('window.__qaErrors||[]');if(result.errors.length)throw Error('Runtime errors');result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
