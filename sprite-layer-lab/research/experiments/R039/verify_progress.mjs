import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R039';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R039-final-'+Date.now()+'#version=R039-CANDIDATE&direction=SE&frame=0&inspection=R039-material');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));const choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R039-CANDIDATE';i++)await pause(30);
  check(state.version==='R039-CANDIDATE','actualcandidate');const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('blade-material-fixed-crop.png'),'actualcomparison');check(document.getElementById('status').textContent.includes('退回'),'rejectionvisible');
  check(frames()[0].verdict==='REJECTED_END_SEAMS_HIGHLIGHT_STREAKS','only materialrejected');check(frames()[1].verdict==='SHARED_ORIGINAL_SOURCE_UNKNOWN','commonF03notnewrejection');
  check(currentDirection().playback_mode==='once','sameoncepolicy');choose('inspection','final');await image.decode();
  check(image.naturalWidth===1254&&frames()[0].layers.length===6,'actual6layerF02');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R039 svg.flowchart'),'actualworkflow');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R039"]');i++)await pause(30);
  choose('progress-direction','SE');choose('progress-run','R039');choose('progress-frame','F02');document.querySelector('[data-stage="frame_review"]').click();
  check(document.getElementById('progress-stage-status').textContent.includes('未通過'),'AIrejectstage');check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',actual_run:'R039',actual_frame:'F02',AI_disposition:'REJECT_MATERIAL',owner:'NOT_REVIEWED',actual_layers:6,shared_F03_B_not_rejected:true,workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/progress-viewer.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/progress-browser.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
}catch(error){fs.writeFileSync(base+'/checks/progress-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
