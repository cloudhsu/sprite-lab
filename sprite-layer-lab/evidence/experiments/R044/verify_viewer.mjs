import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R044';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R044-'+Date.now()+'#version=R044-RGB-B&direction=SE&frame=1&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R044-RGB-B';i++)await pause(30);check(state.version==='R044-RGB-B','version');check(currentDirection().playback_mode==='once'&&canPlay(),'once');check(frames().map(f=>f.duration_ms).join(',')==='90,140,65','timing');let decodes=0;
  for(const version of ['R044-CONTROL','R044-RGB-B']){choose('version',version);for(let i=0;i<3;i++){selectFrame(i);await document.getElementById('final-image').decode();decodes++;}selectFrame(1);for(const diag of frames()[1].diagnostics){choose('inspection',diag.id);await document.getElementById('final-image').decode();decodes++;}choose('inspection','final');}
  selectFrame(0);document.getElementById('play').click();await pause(650);check(!state.playing&&state.frame===2,'oncehold');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R044 svg.flowchart'),'flowchart');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R044"]');i++)await pause(30);choose('progress-direction','SE');choose('progress-run','R044');choose('progress-frame','F03');document.querySelector('[data-stage="frame_review"]').click();check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',run:'R044',actual_image_decodes:decodes,durations_ms:[90,140,65],once_holds_F04:true,full_attack:false,owner:'NOT_REVIEWED',perceptual_motion_quality:'NOT_ASSESSED_BY_BROWSER_ASSERTIONS',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
