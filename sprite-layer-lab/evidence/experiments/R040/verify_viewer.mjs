import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R040';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R040-'+Date.now()+'#version=R040-WIDTH&direction=SE&frame=1&inspection=R040-component');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&state.version!=='R040-WIDTH';i++)await pause(30);
  check(state.version==='R040-WIDTH','newversion');check(frames().length===3,'not8frames');check(frames().every(f=>f.verdict==='MEASUREMENT_ONLY_ART_UNKNOWN'),'artunknown');
  const original=state.catalog.versions.find(v=>v.id==='R038-CANDIDATE');check(frames().every((f,i)=>f.image===original.directions.SE.frames[i].image),'originalimages');
  let decoded=0,layerCount=0;
  for(let i=0;i<3;i++){
   selectFrame(i);layerCount+=frames()[i].layers.length;
   for(const lane of ['component','final','mesh']){const e=document.getElementById('inspection');e.value='R040-'+lane;e.dispatchEvent(new Event('change'));const im=document.getElementById('final-image');await im.decode();check(im.naturalWidth===1254&&im.src.endsWith(frames()[i].id+'-'+lane+'-measured1254.png'),'actualdiag');decoded++;}
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R040 svg.flowchart'),'actualflow');check(doc.querySelector('#method-R040-widths').textContent.includes('23.652'),'tablevalue');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R040"]');i++)await pause(30);
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};choose('progress-direction','SE');choose('progress-run','R040');choose('progress-frame','F03');document.querySelector('[data-stage="frame_review"]').click();
  check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',run:'R040',frame:'F03',original_frames_unchanged:true,new_diagnostic_decodes:decoded,retained_layer_references:layerCount,new_formal_frames:0,owner:'NOT_REVIEWED',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(error)},null,2)+'\n');throw error;}finally{await close();}
