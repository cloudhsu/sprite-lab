import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R037';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const before=read(base+'/checks/catalog-before-R037.json'),now=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...now,versions:now.versions.filter(v=>!v.id.startsWith('R037-'))},before);
const expected=['CONTROL','CANDIDATE'].map(group=>({id:'R037-'+group,group,sha:crypto.createHash('sha256').update(fs.readFileSync(base+'/composites/'+group+'.png')).digest('hex')}));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R037-'+Date.now()+'#version=R037-CANDIDATE&direction=SE&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(expected){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  const choose=(id,value)=>{const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R037-CANDIDATE';i++)await pause(40);
  check(state.version==='R037-CANDIDATE','deeplink');const im=document.getElementById('final-image');await im.decode();
  const results=[];
  for(const row of expected){
   choose('version',row.id);document.querySelector('[data-direction="SE"]').click();choose('inspection','final');await im.decode();document.getElementById('composite-opaque').click();
   check(frames().length===1&&frames()[0].diagnostic_only,'single diagnostic');
   check(im.naturalWidth===1254&&im.naturalHeight===1254,'nativecanvas');
   check(document.getElementById('play').disabled,'no fake animation');
   check(document.getElementById('composite-preview-note').textContent.includes('診斷合成圖'),'accurate diagnostic label');
   const bytes=await(await fetch(im.src,{cache:'no-store'})).arrayBuffer();const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');check(hash===row.sha,'exact outputbytes');
   check(frames()[0].layers.length===5,'five actual layers');
   check(frames()[0].sources.filter(v=>v.path.endsWith('complete-arm1024.png')||v.path.endsWith('complete-weapon1024.png')).length===2,'complete parent links');
   const slider=document.getElementById('composite-opacity');slider.value='50';slider.dispatchEvent(new Event('input'));
   const toggle=document.getElementById('composite-xray');toggle.checked=true;toggle.dispatchEvent(new Event('change'));
   const canvas=document.getElementById('composite-xray-canvas');for(let i=0;i<300&&canvas.dataset.state!=='ready';i++)await pause(30);
   check(canvas.dataset.state==='ready'&&canvas.dataset.opacity==='0.5'&&canvas.dataset.layers==='5','50percent real layer preview');
   document.getElementById('composite-opaque').click();
   for(const d of frames()[0].diagnostics){choose('inspection',d.id);await im.decode();}
   choose('inspection','final');await im.decode();results.push({id:row.id,native_canvas:1254,exact_sha256:hash,layers:5,diagnostics:5,opacity_xray:'PASS'});
  }
  choose('version','R016-V002');document.querySelector('[data-direction="SE"]').click();choose('inspection','final');await im.decode();
  check(document.getElementById('composite-preview-note').textContent==='顯示 100% 正式合成圖。','old default unchanged');
  choose('version','R037-CANDIDATE');document.querySelector('[data-direction="SE"]').click();
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R037"]');i++)await pause(40);
  choose('progress-direction','SE');choose('progress-run','R037');choose('progress-frame','F03');
  document.querySelector('[data-stage="compose"]').click();check(document.getElementById('progress-stage-status').textContent.includes('已執行'),'compose stage actualdone');
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'owner unknown');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  check(!!doc.querySelector('#method-R037 svg.flowchart'),'actualworkflowSVG');
  return {status:'PASS',entries:results,prior_formal_preview_label_unchanged:true,actual_progress_run:'R037',compose:'DONE_DIAGNOSTIC',owner:'NOT_REVIEWED',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')('+JSON.stringify(expected)+')');
 fs.writeFileSync(base+'/checks/viewer-progress.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify({...result,prior_catalog_versions_identical:before.versions.length},null,2)+'\n');console.log(JSON.stringify(result));
}catch(error){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
