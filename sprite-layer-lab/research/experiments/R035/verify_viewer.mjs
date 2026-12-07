import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R035';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const before=read('sprite-layer-lab/evidence/experiments/R034/checks/catalog-before-R034.json');
const current=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...current,versions:current.versions.filter(v=>!['R034-CONTROL','R035-DIAG'].includes(v.id))},before);
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R035-'+Date.now()+'#version=R035-DIAG&direction=SE&frame=0&inspection=R035-compare');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&state.version!=='R035-DIAG';i++)await pause(40);
  check(state.version==='R035-DIAG','deep link');const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('target-comparison-reading.png'),'actual comparison');
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  const rows=[];
  for(const id of ['R034-CONTROL','R035-DIAG']){
   choose('version',id);document.querySelector('[data-direction="SE"]').click();choose('inspection','final');await image.decode();
   check(frames().length===1&&frames()[0].source_only,'diagnostic only');
   check(document.getElementById('final-title').textContent.includes('非人物')||document.getElementById('final-title').textContent.includes('非正式人物'),'no character title');
   check(document.getElementById('play').disabled&&document.getElementById('composite-opacity').disabled,'no playback/production control');
   check(document.getElementById('composition-record').hidden,'no false recipe');
   for(const d of frames()[0].diagnostics){choose('inspection',d.id);await image.decode();}
   if(id==='R035-DIAG'){
    check(frames()[0].layers.length===3,'retained diagnostic parts');
    check(frames()[0].verdict==='FAIL_PARTITION_ARTIFICIAL_SEAMS','actual AI rejection is visible');
    check(frames()[0].diagnostics.some(d=>d.label.includes('來源alpha大於0')),'sourcealpha distinct from binarymask');
   }
   rows.push({id,inspections:frames()[0].diagnostics.length+1,verdict:frames()[0].verdict});
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  for(const id of ['R034','R035'])check(!!doc.querySelector('#method-'+id+' svg.flowchart'),'workflow '+id);
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R035"]');i++)await pause(40);
  choose('progress-direction','SE');
  for(const id of ['R034','R035']){
   choose('progress-run',id);choose('progress-frame','F03');document.querySelector('[data-stage="guide"]').click();
   check(document.getElementById('progress-stage-status').textContent.includes(id==='R034'?'停止':'已執行'),'actual guide status '+id);
   for(const stage of ['generate','compose']){document.querySelector('[data-stage="'+stage+'"]').click();check(document.getElementById('progress-stage-status').textContent.includes('未開始'),'not started '+id+stage);}
   check(document.getElementById('progress-owner').textContent.includes('未審閱'),'owner unreviewed');
  }
  return {status:'PASS',entries:rows,workflow_sources:doc.querySelectorAll('.method-card').length,actual_progress_runs:['R034','R035'],new_characters:0,new_animations:0};
 }.toString()+')()');
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/checks/viewer-progress.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify({...result,prior_catalog_versions_identical:before.versions.length},null,2)+'\n');console.log(JSON.stringify(result));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n');throw e;}finally{await close();}
