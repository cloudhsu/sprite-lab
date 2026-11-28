import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R046';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R046-'+Date.now()+'#version=R046-D&direction=NE&frame=1&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R046-D';i++)await pause(30);check(state.version==='R046-D','version');let decodes=0;
  for(const version of ['R045-SOURCE','R046-B','R046-C','R046-A','R046-D']){
   choose('version',version);check(state.direction==='NE','direction');
   const seq=['R046-A','R046-D'].includes(version);check(frames().length===(seq?3:1),'coverage');check(canPlay()===seq,'playeligibility');
   for(let i=0;i<frames().length;i++){selectFrame(i);await document.getElementById('final-image').decode();decodes++;}
   selectFrame(seq?1:0);for(const diag of frames()[state.frame].diagnostics){choose('inspection',diag.id);await document.getElementById('final-image').decode();decodes++;}choose('inspection','final');
  }
  check(currentVersion().status==='LOCAL_DECOMPOSITION_SUPPORTED_SEQUENCE_DESIGN_HELD','actualterminalhold');check(frames().map(f=>f.duration_ms).join(',')==='90,140,65','timing');selectFrame(0);document.getElementById('play').click();await pause(650);check(!state.playing&&state.frame===2,'oncehold');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');for(const id of ['R045','R046'])check(!!doc.querySelector('#method-'+id+' svg.flowchart'),'flow '+id);
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R046"]');i++)await pause(30);choose('progress-direction','NE');choose('progress-run','R046');choose('progress-frame','F03');document.querySelector('[data-stage="sequence_review"]').click();check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',versions:5,direction:'NE',actual_image_decodes:decodes,once_holds_F04:true,durations_ms:[90,140,65],sequence_design:'HELD',full_attack:false,owner:'NOT_REVIEWED',live_perceptual_quality:'NOT_ASSESSED_BY_BROWSER',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
