import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R042';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R042-'+Date.now()+'#version=R042-SOURCE&direction=SE&frame=0&inspection=R042-length');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R042-SOURCE';i++)await pause(30);check(state.version==='R042-SOURCE','actualsource');check(frames().length===1&&frames()[0].id==='F02','oneF02');check(frames()[0].source_only&&!canPlay(),'noanimation');check(currentVersion().status==='REJECTED_SOURCE_GEOMETRY','rejectvisible');let decodes=0;
  for(const key of ['final',...frames()[0].diagnostics.map(v=>v.id)]){choose('inspection',key);const im=document.getElementById('final-image');await im.decode();check(im.naturalWidth>0,'actualimage');decodes++;}
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R042 svg.flowchart'),'flow');check(doc.querySelector('#method-R042').textContent.includes('82.608'),'translationrecord');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R042"]');i++)await pause(30);choose('progress-direction','SE');choose('progress-run','R042');choose('progress-frame','F02');document.querySelector('[data-stage="frame_review"]').click();check(document.getElementById('progress-stage-status').textContent.includes('未通過'),'sourcefail');check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',run:'R042',frame:'F02',actual_original_diagnostic_decodes:decodes,raw_source_retained:true,new_candidate_composite:false,new_animation:false,owner:'NOT_REVIEWED',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(error)},null,2)+'\n');throw error;}finally{await close();}
