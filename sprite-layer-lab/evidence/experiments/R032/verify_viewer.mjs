import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R032';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const before=read(base+'/checks/catalog-before-R032.json'),current=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...current,versions:current.versions.filter(v=>v.id!=='R032-GUIDE')},before);
const expected=crypto.createHash('sha256').update(fs.readFileSync(base+'/inputs/unmarked-near192-to1024.png')).digest('hex');
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R032-'+Date.now()+'#version=R032-GUIDE&direction=SE&frame=0&inspection=R032-points');
try{
 const result=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&state.version!=='R032-GUIDE';i++)await pause(40);
  check(state.version==='R032-GUIDE','guide deep link');const image=document.getElementById('final-image');await image.decode();
  check(frames().length===1&&frames()[0].source_only,'one guide-only frame');
  const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
  check(document.getElementById('final-title').textContent==='量點校準導引／非AI人物成果','no final-art title');
  check(image.naturalWidth===1024&&image.naturalHeight===1024,'untouched guide canvas');
  const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');check(hash===${JSON.stringify(expected)},'guide hash');
  check(document.getElementById('play').disabled&&document.getElementById('composite-opacity').disabled,'no playback/composite');
  check(document.getElementById('composition-record').hidden,'no false recipe');
  for(const d of frames()[0].diagnostics){select.value=d.id;select.dispatchEvent(new Event('change'));await image.decode();}
  const images=frames()[0].diagnostics.length+1;
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R032 svg.flowchart'),'flowchart SVG');
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R032"]');i++)await pause(40);
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  choose('progress-direction','SE');choose('progress-run','R032');choose('progress-frame','F03');
  document.querySelector('[data-stage="guide"]').click();check(document.getElementById('progress-stage-status').textContent.includes('已執行'),'guide-stage done');
  document.querySelector('[data-stage="generate"]').click();check(document.getElementById('progress-stage-status').textContent.includes('未開始'),'no fake image generation');
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'no owner acceptance');
  return {status:'PASS',guide_inspections:images,all_images_decoded:true,guide_sha256:hash,guide_only_no_generation:true,actual_progress_run:'R032',workflow_sources:doc.querySelectorAll('.method-card').length};
 })()`});
 assert(!result.exceptionDetails,JSON.stringify(result.exceptionDetails));
 const screenshot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/checks/viewer.png',Buffer.from(screenshot.data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify({...result.result.value,prior_versions_identical:before.versions.length,new_model_sources:0,new_final_characters:0,new_animations:0},null,2)+'\n');console.log(JSON.stringify(result.result.value));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n');throw e;}finally{await close();}
