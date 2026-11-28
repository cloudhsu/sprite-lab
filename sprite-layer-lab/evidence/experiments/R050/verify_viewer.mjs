import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R050';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R050-'+Date.now()+'#version=R050-POLICY&direction=NW&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R050-POLICY';i++)await pause(30);check(state.version==='R050-POLICY','version');let decodes=0;const rows=[];
  for(const version of ['R050-CONTROL','R050-POLICY']){
   choose('version',version);check(state.direction==='NW'&&frames().length===8&&canPlay(),'NWcomplete');check(currentDirection().playback_mode==='loop','loop');
   check(frames().map(f=>f.duration_ms).join(',')==='90,90,140,65,65,95,110,90','timing');const counts=version.endsWith('CONTROL')?[5,6,6,6,5,5,6,5]:[4,5,5,5,4,4,6,4];
   for(let i=0;i<8;i++){selectFrame(i);choose('inspection','final');await document.getElementById('final-image').decode();decodes++;check(frames()[i].layers.length===counts[i],'phasecount '+i);}
   selectFrame(6);for(const diagnostic of frames()[6].diagnostics){choose('inspection',diagnostic.id);await document.getElementById('final-image').decode();decodes++;}choose('inspection','final');rows.push({version,layers:counts});
  }
  selectFrame(0);choose('speed','1');const trace=[{frame:0,t:performance.now()}],original=selectFrame;selectFrame=function(...args){const r=original(...args);if(state.playing)trace.push({frame:state.frame,t:performance.now()});return r;};
  document.getElementById('play').click();for(let i=0;i<300&&trace.length<9;i++)await pause(10);stop();selectFrame=original;check(trace.length>=9,'cycle');const cycle=trace.slice(0,9),order=cycle.map(v=>v.frame);check(order.join(',')==='0,1,2,3,4,5,6,7,0','wrap');const ms=cycle[8].t-cycle[0].t;check(Math.abs(ms-745)<150,'softwaretime');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(doc.querySelectorAll('#method-R050 svg.flowchart rect[data-node-id]').length===9,'9flownodes');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R050"]');i++)await pause(30);choose('progress-direction','NW');choose('progress-run','R050');choose('progress-frame','F07');document.querySelector('[data-stage="sequence_review"]').click();check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerexplicit');
  return {status:'PASS',versions:2,direction:'NW',frames_per_version:8,actual_image_decodes:decodes,rows,configured_duration_ms:745,software_cycle_ms:ms,software_intervals_ms:cycle.slice(1).map((v,i)=>v.t-cycle[i].t),observed_phase_order:order,timing_tolerance_ms:150,scope:'Software callbacks/source decode, not GPUrecording orsubjective liveartreview',F08_F01_samepose_configured_ms:180,live1x:'UNKNOWN',owner:'NOT_REVIEWED',workflow_nodes:9};
 }.toString()+')()');fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
