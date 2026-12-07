import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R038';
const data=JSON.parse(fs.readFileSync('sprite-layer-lab/viewer/progress.json','utf8'));
const run=data.runs.find(v=>v.id==='R038'),stage=run.clip_stages.sequence_review;
assert.equal(stage.coverage,3);assert.equal(stage.expected,8);assert.equal(stage.execution,'IN_PROGRESS');assert.equal(stage.partial,true);assert.equal(data.warnings.length,0);
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R038-progress-'+Date.now()+'#version=R038-CANDIDATE&direction=SE&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R038-CANDIDATE';i++)await pause(30);
  check(state.version==='R038-CANDIDATE','actual version');await document.getElementById('final-image').decode();
  check(frames().length===3&&frames()[0].diagnostic_only,'three diagnostic exposures');
  check(document.getElementById('status').textContent.includes('1倍速'),'honest visual status');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  check(!!doc.querySelector('#method-R038 svg.flowchart'),'renderedactualflow');
  document.querySelector('[data-lab-view="progress"]').click();
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R038"]');i++)await pause(30);
  choose('progress-direction','SE');choose('progress-run','R038');choose('progress-frame','CLIP');
  document.querySelector('[data-stage="sequence_review"]').click();
  check(document.querySelector('[data-stage="sequence_review"]').textContent.includes('3/8'),'partial threeofeight visible');
  choose('progress-frame','F03');document.querySelector('[data-stage="sequence_review"]').click();
  check(document.getElementById('progress-stage-status').textContent.includes('已執行'),'F03 relateddiagnostic done');
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',actual_version:'R038-CANDIDATE',actual_run:'R038',related_frames:3,expected_full_action_frames:8,full_sequence_completion:false,owner:'NOT_REVIEWED',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/progress-viewer.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/progress-browser.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
}catch(error){fs.writeFileSync(base+'/checks/progress-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
