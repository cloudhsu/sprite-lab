import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R033';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const before=read(base+'/checks/catalog-before-R033.json'),current=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...current,versions:current.versions.filter(v=>!v.id.startsWith('R033-'))},before);
const expected=['A','B'].map(group=>({group,id:'R033-'+group,sha:hash(base+'/previews/'+group+'-weapon_then_complete_arm.png')}));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R033-'+Date.now()+'#version=R033-A&direction=SE&frame=0&inspection=R033-orders');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(expected){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&state.version!=='R033-A';i++)await pause(40);
  check(state.version==='R033-A','deep link');const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('A-order-reading.png'),'reading panel deep link');
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  const results=[];
  for(const row of expected){
   choose('version',row.id);document.querySelector('[data-direction="SE"]').click();
   check(frames().length===1&&frames()[0].source_only,'diagnostic only');choose('inspection','final');await image.decode();
   check(document.getElementById('final-title').textContent==='手劍定位診斷／非正式人物合成','no false character title');
   check(image.naturalWidth===1024&&image.naturalHeight===1024,'fixed canvas');
   check(frames()[0].verdict==='UNKNOWN_NOT_EXCLUDED','no contact PASS');
   const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();
   const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
   check(digest===row.sha,'exact diagnostic bytes');
   check(document.getElementById('play').disabled&&document.getElementById('composite-opacity').disabled,'no animation/composite controls');
   check(document.getElementById('composition-record').hidden,'no formal recipe');
   for(const d of frames()[0].diagnostics){choose('inspection',d.id);await image.decode();}
   check(frames()[0].layers.length===2,'complete hand and weapon links');
   check(frames()[0].sources.some(v=>v.label==='生效契約v2'&&v.path.endsWith('trial-v2.json')),'active contract v2');
   results.push({id:row.id,inspections:frames()[0].diagnostics.length+1,sha256:digest});
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  check(!!doc.querySelector('#method-R033 svg.flowchart'),'actual flow SVG');
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R033"]');i++)await pause(40);
  choose('progress-direction','SE');choose('progress-run','R033');choose('progress-frame','F03');
  document.querySelector('[data-stage="register"]').click();check(document.getElementById('progress-stage-status').textContent.includes('已執行'),'register diagnostic done');
  for(const stage of ['generate','compose']){document.querySelector('[data-stage="'+stage+'"]').click();check(document.getElementById('progress-stage-status').textContent.includes('未開始'),'no fake '+stage);}
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'no owner acceptance');
  return {status:'PASS',entries:results,workflow_sources:doc.querySelectorAll('.method-card').length,actual_progress_run:'R033',generate_and_compose:'NOT_STARTED',new_animation:'NOT_CREATED'};
 }.toString()+')('+JSON.stringify(expected)+')');
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/checks/viewer-progress.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify({...result,prior_catalog_versions_identical:before.versions.length},null,2)+'\n');console.log(JSON.stringify(result));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n');throw e;}finally{await close();}
