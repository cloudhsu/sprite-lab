import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R036';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const before=read(base+'/checks/catalog-before-R036.json'),current=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...current,versions:current.versions.filter(v=>!v.id.startsWith('R036-'))},before);
const expected=['A','B'].map(group=>({group,id:'R036-'+group,sha:hash(base+'/attempts/R036-SE-F03-CONTACT-'+group+'-A01/raw.png')}));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R036-'+Date.now()+'#version=R036-A&direction=SE&frame=0&inspection=R036-pair');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(expected){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&state.version!=='R036-A';i++)await pause(40);
  check(state.version==='R036-A','deep link');const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('A-B-actual-raw-windows.png'),'reading panel deep link');
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  const results=[];
  for(const row of expected){
   choose('version',row.id);document.querySelector('[data-direction="SE"]').click();
   check(frames().length===1&&frames()[0].source_only,'diagnostic only');choose('inspection','final');await image.decode();
   check(document.getElementById('final-title').textContent==='新接觸窗原圖／非完整人物','no false character title');
   check(image.naturalWidth===1254&&image.naturalHeight===1254,'fixed canvas');
   check(frames()[0].verdict===(row.group==='A'?'FAIL_LOCAL_WINDOW_JOIN':'LOCAL_VISUAL_SUPPORTED_GEOMETRY_UNKNOWN'),'separate actual local verdicts');
   const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();
   const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
   check(digest===row.sha,'exact diagnostic bytes');
   check(document.getElementById('play').disabled&&document.getElementById('composite-opacity').disabled,'no animation/composite controls');
   check(document.getElementById('composition-record').hidden,'no formal recipe');
   for(const d of frames()[0].diagnostics){choose('inspection',d.id);await image.decode();}
   check(frames()[0].layers.length===3,'complete hand and weapon links');
   check(frames()[0].sources.some(v=>v.label==='contracts/preflight-v1.json'&&v.path.endsWith('preflight-v1.json')),'active contract v2');
   results.push({id:row.id,inspections:frames()[0].diagnostics.length+1,sha256:digest});
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  check(!!doc.querySelector('#method-R036 svg.flowchart'),'actual flow SVG');
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R036"]');i++)await pause(40);
  choose('progress-direction','SE');choose('progress-run','R036');choose('progress-frame','F03');
  document.querySelector('[data-stage="register"]').click();check(document.getElementById('progress-stage-status').textContent.includes('已執行'),'register diagnostic done');
  for(const stage of ['compose']){document.querySelector('[data-stage="'+stage+'"]').click();check(document.getElementById('progress-stage-status').textContent.includes('未開始'),'no fake '+stage);}
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'no owner acceptance');
  return {status:'PASS',entries:results,workflow_sources:doc.querySelectorAll('.method-card').length,actual_progress_run:'R036',generate:'DONE_TWO_NATIVE_SOURCES',compose:'NOT_STARTED',new_animation:'NOT_CREATED'};
 }.toString()+')('+JSON.stringify(expected)+')');
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/checks/viewer-progress.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify({...result,prior_catalog_versions_identical:before.versions.length},null,2)+'\n');console.log(JSON.stringify(result));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n');throw e;}finally{await close();}
