// Actual browser checks of the three views and retained stage evidence.
import fs from 'node:fs';import path from 'node:path';
const out=process.argv[2];if(fs.existsSync(out))throw Error('Preserve earlier QA');
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json(),page=pages.find(p=>p.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
let id=1;const pending=new Map();ws.addEventListener('message',e=>{const v=JSON.parse(e.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.j(Error(JSON.stringify(v.error))):p.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};
const results={};try{
 await call('Page.enable');await call('Runtime.enable');await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 await call('Page.addScriptToEvaluateOnNewDocument',{source:'window.__qaErrors=[];window.addEventListener("error",e=>window.__qaErrors.push(e.message));'});
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/?view=progress&action=idle&direction=NW&run=R011&frame=CLIP&stage=design'});await new Promise(r=>setTimeout(r,1300));
 results.idle=await evaluate(`(async()=>{const g=id=>document.getElementById(id),a=(ok,msg)=>{if(!ok)throw Error(msg);};
  a(!g('progress-view').hidden&&g('art-view').hidden&&g('workflow-view').hidden,'Progress deep link');a(g('progress-action').options.length===8,'Eight actions');a(document.querySelectorAll('.progress-stage').length===8,'Eight stages');
  a(g('progress-context').textContent.includes('3格試驗方案／未定稿'),'Provisional idle3');a(g('progress-frame').options.length===4,'Clip plus3 proposed poses');a(g('progress-stage-status').textContent.includes('已規劃'),'Actual plan receipt');a(!g('progress-artifacts').querySelector('img'),'No invented idle pictures');
  a(g('progress-summary').textContent.includes('已接受完整方向 0'),'No invented accepted clips');
  let verified=0;for(const a of document.querySelectorAll('#progress-artifacts a')){if(!(await fetch(a.href)).ok)throw Error('Missing snapshot');verified++;}return {idle3Provisional:true,noInventedArt:true,eightStages:true,actualSnapshotLinks:verified};})()`);
 results.history=await evaluate(`(async()=>{const g=id=>document.getElementById(id),a=(ok,msg)=>{if(!ok)throw Error(msg);},change=(id,value)=>{g(id).value=value;g(id).dispatchEvent(new Event('change'));};
  change('progress-action','atk01');g('progress-example').click();a(g('progress-run').value==='R009'&&g('progress-frame').value==='F05','Historical example');
  a(g('progress-context').textContent.includes('歷史試驗'),'History labelled');a(g('progress-artifacts').querySelectorAll('img').length===6,'Actual final plus5layers');
  document.querySelector('[data-stage=generate]').click();a(g('progress-stage-status').textContent.includes('未通過'),'Failure retained');a(g('progress-artifacts').querySelectorAll('img').length===2,'Two actual raw images');
  a(g('progress-artifacts').textContent.includes('A01/prompt.txt')&&g('progress-artifacts').textContent.includes('A02/prompt.txt'),'Both prompts');
  const links=new Set([...document.querySelectorAll('#progress-view a[href]')].map(a=>a.href));for(const url of links)a((await fetch(url)).ok,'Broken evidence '+url);
  for(const im of g('progress-artifacts').querySelectorAll('img')){im.loading='eager';await im.decode();a(im.naturalWidth===1254,'Actual raw dimensions');}
  a(document.querySelectorAll('#progress-journal details a').length>20,'Per-event evidence links');
  change('progress-frame','CLIP');document.querySelector('[data-stage=sequence_review]').click();a(g('progress-stage-status').textContent==='未開始 · 未檢查','Notstarted sequence is not progress');a(document.querySelector('[data-stage=sequence_review]').textContent.includes('0/8格'),'Zero coverage');
  return {rawImagesDecoded:2,verifiedEvidenceLinks:links.size,perEventLinks:true,noFakeSequenceProgress:true};})()`);
 await evaluate(`document.getElementById('progress-frame').value='F05';document.getElementById('progress-frame').dispatchEvent(new Event('change'));document.querySelector('[data-stage=compose]').click();`);
 const desktop=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'stage-desktop.png'),Buffer.from(desktop.data,'base64'));
 results.views=await evaluate(`(async()=>{const g=id=>document.getElementById(id),a=(ok,msg)=>{if(!ok)throw Error(msg);};
  document.querySelector('[data-lab-view=art]').click();a(!g('art-view').hidden&&g('progress-view').hidden,'Existing art view');
  g('version').value='R004-G3D-V05';g('version').dispatchEvent(new Event('change'));a(!g('play').disabled,'Existing guide sequence');
  for(let i=0;i<150&&document.querySelector('.motion-reference-overlay').dataset.version!=='R004-G3D-V05';i++)await new Promise(r=>setTimeout(r,20));a(document.querySelector('.motion-reference-overlay line'),'Declared ground reference');
  const y=document.querySelector('.motion-reference-overlay line').getAttribute('y1');a(Math.abs(Number(y)-391.86698194495125)<.001,'Camera ground origin');
  g('scrubber').value='4';g('scrubber').dispatchEvent(new Event('input'));for(let i=0;i<150&&document.querySelector('.motion-reference-overlay').dataset.frame!=='F05';i++)await new Promise(r=>setTimeout(r,20));a(document.querySelector('.motion-reference-overlay line').getAttribute('y1')===y,'Fixed ground throughF05');a(g('motion-reference-note').textContent.includes('0.00, 0.00'),'Declared pivot delta');a(!g('animated-image').style.transform,'Never translate sprite by bbox');const before=g('scrubber').value;
  document.querySelector('[data-lab-view=progress]').click();document.dispatchEvent(new KeyboardEvent('keydown',{code:'Space',key:' ',bubbles:true}));document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));a(g('play').textContent==='播放'&&g('scrubber').value===before,'Hidden art keyboard isolation');
  document.querySelector('[data-lab-view=workflow]').click();for(let i=0;i<150&&!g('method-visible-workflow');i++)await new Promise(r=>setTimeout(r,20));a(g('method-visible-workflow'),'Readable stage guide');
  document.querySelector('[data-lab-view=progress]').click();return {allThreeViews:true,existingAnimationIntact:true,keyboardIsolated:true,readableWorkflow:true,fixedGroundAndPivot:true,noSpriteRecentering:true};})()`);
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await evaluate(`document.getElementById('progress-frame').value='F05';document.getElementById('progress-frame').dispatchEvent(new Event('change'));document.querySelector('[data-stage=compose]').click();`);await new Promise(r=>setTimeout(r,100));
 results.mobileNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!results.mobileNoOverflow)throw Error('Mobile progress overflow');
 const mobile=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(path.dirname(out),'stage-mobile.png'),Buffer.from(mobile.data,'base64'));
 results.errors=await evaluate('window.__qaErrors');if(results.errors.length)throw Error('Runtime browser errors');results.status='PASS';fs.writeFileSync(out,JSON.stringify(results,null,2));process.stdout.write(JSON.stringify(results));
}catch(error){results.status='FAIL';results.error=String(error);fs.writeFileSync(out,JSON.stringify(results,null,2));throw error;}finally{ws.close();}
