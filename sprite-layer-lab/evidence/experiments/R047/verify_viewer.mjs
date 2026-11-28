import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R047';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R047-'+Date.now()+'#version=R047-SINGLE-SOURCE&direction=NE&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R047-SINGLE-SOURCE';i++)await pause(30);check(state.version==='R047-SINGLE-SOURCE','version');let decodes=0;
  for(const version of ['R047-CONTROL','R047-SINGLE-SOURCE']){
   choose('version',version);check(state.direction==='NE'&&frames().length===8&&canPlay(),'completeNE');check(currentDirection().playback_mode==='loop','loop');
   check(frames().map(f=>f.duration_ms).join(',')==='90,90,140,65,65,95,110,90','originaltiming');for(let i=0;i<8;i++){selectFrame(i);await document.getElementById('final-image').decode();decodes++;}
   selectFrame(2);check(frames()[2].layers.length===(version.endsWith('CONTROL')?6:5),'actualsources');
   for(const diag of frames()[2].diagnostics){choose('inspection',diag.id);await document.getElementById('final-image').decode();decodes++;}choose('inspection','final');
  }
  selectFrame(0);choose('speed','1');const trace=[{frame:0,t:performance.now()}],original=selectFrame;
  selectFrame=function(...args){const r=original(...args);if(state.playing)trace.push({frame:state.frame,t:performance.now()});return r;};
  document.getElementById('play').click();for(let i=0;i<300&&trace.length<9;i++)await pause(10);stop();selectFrame=original;
  check(trace.length>=9,'cycleobserved');const cycle=trace.slice(0,9);check(cycle.map(v=>v.frame).join(',')==='0,1,2,3,4,5,6,7,0','phaseandwrap');const intervals=cycle.slice(1).map((v,i)=>v.t-cycle[i].t),cyclems=cycle[8].t-cycle[0].t;check(Math.abs(cyclems-745)<150,'softwarecycletiming');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R047 svg.flowchart'),'flow');
  const progress=await(await fetch('progress.json',{cache:'no-store'})).json();
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R047"]');i++)await pause(30);choose('progress-direction','NE');choose('progress-run','R047');choose('progress-frame','F03');document.querySelector('[data-stage="sequence_review"]').click();check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',versions:2,direction:'NE',frames_per_version:8,actual_image_decodes:decodes,configured_duration_ms:745,software_cycle_ms:cyclems,software_intervals_ms:intervals,observed_phase_order:cycle.map(v=>v.frame),timing_tolerance_ms:150,timing_scope:'Software callbacks andsource decode, not GPUvideo orsubjective liveartreview',F08_F01_samepose_configured_ms:180,owner:'NOT_REVIEWED',live_perceptual_quality:'UNKNOWN',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
