import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R049';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R049-'+Date.now()+'#version=R049-E&direction=NW&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R049-E';i++)await pause(30);check(state.version==='R049-E','version');let decodes=0;const rows=[];
  for(const key of ['A','B','C','D','E']){choose('version','R049-'+key);check(state.direction==='NW'&&frames().length===1&&!canPlay(),'singleonly');choose('inspection','final');await document.getElementById('final-image').decode();decodes++;
   check(frames()[0].layers.length===(key==='B'?5:6),'layercount');for(const diag of frames()[0].diagnostics){choose('inspection',diag.id);await document.getElementById('final-image').decode();decodes++;}choose('inspection','final');rows.push({key,actual_layers:frames()[0].layers.length,playback:false});}
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(doc.querySelectorAll('#method-R049 svg.flowchart rect[data-node-id]').length===8,'8flownodes');
  const progress=await(await fetch('progress.json',{cache:'no-store'})).json(),run=progress.runs.find(r=>r.id==='R049');check(run.records.some(r=>r.event_id==='R049-S03-REVIEW'&&r.owner_review.status==='NOT_REVIEWED'),'ownerexplicit');
  return {status:'PASS',versions:5,frames_per_version:1,actual_image_decodes:decodes,rows,animation_export:'NOT_RUN_LOCAL_ONLY',workflow_nodes:8,live1x:'UNKNOWN',owner:'NOT_REVIEWED'};
 }.toString()+')()');fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
