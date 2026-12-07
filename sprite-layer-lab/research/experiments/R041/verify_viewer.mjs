import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R041';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R041-'+Date.now()+'#version=R041-B&direction=SE&frame=0&inspection=R041-pair');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R041-B';i++)await pause(30);
  check(state.version==='R041-B','newversion');let decoded=0,layerCounts=[];
  for(const group of ['A','B']){
   choose('version','R041-'+group);check(frames().length===1&&frames()[0].id==='F03','oneF03');check(!canPlay()&&document.getElementById('play').disabled,'notanimation');check(frames()[0].verdict==='HISTORICAL_SOURCE_MEASUREMENT_ONLY_ART_UNKNOWN','artunknown');
   const frame=frames()[0];check(frame.image.endsWith(group==='A'?'A-old-final1254.png':'B-current-final1254.png'),'exactsourcepath');layerCounts.push(frame.layers.length);
   for(const lane of ['final','R041-pair','R041-final-pair','R041-component','R041-final']){choose('inspection',lane);const im=document.getElementById('final-image');await im.decode();check(im.naturalWidth>0,'actualdecode');decoded++;}
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');check(!!doc.querySelector('#method-R041 svg.flowchart'),'flow');check(doc.querySelector('#method-R041-widths').textContent.includes('25.660'),'table');
  document.querySelector('[data-lab-view="progress"]').click();for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R041"]');i++)await pause(30);choose('progress-direction','SE');choose('progress-run','R041');choose('progress-frame','F03');document.querySelector('[data-stage="frame_review"]').click();check(document.getElementById('progress-owner').textContent.includes('未審閱'),'ownerunknown');
  return {status:'PASS',run:'R041',frame:'F03',new_version_options:2,diagnostic_and_original_decodes:decoded,layer_counts:layerCounts,new_animation:false,owner:'NOT_REVIEWED',workflow_sources:doc.querySelectorAll('.method-card').length};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(error)},null,2)+'\n');throw error;}finally{await close();}
