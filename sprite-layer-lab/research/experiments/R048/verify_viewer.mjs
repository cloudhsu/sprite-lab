import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R048';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R048-'+Date.now()+'#version=R048-NW-PREFLIGHT&direction=NW&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R048-NW-PREFLIGHT';i++)await pause(30);check(state.version==='R048-NW-PREFLIGHT','version');let decodes=0;const coverage=[];
  for(const version of ['R048-CONTROL','R048-OMIT']){
   choose('version',version);
   for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
    document.querySelector('[data-direction="'+direction+'"]').click();const na=version==='R048-OMIT'&&['SW','W'].includes(direction);
    check(frames().length===(na?0:2),'framecount '+version+'/'+direction);check(!canPlay(),'nonadjacent noanimation');
    for(let i=0;i<frames().length;i++){selectFrame(i);choose('inspection','final');await document.getElementById('final-image').decode();decodes++;}
    if(!na){choose('inspection','R048-sources');await document.getElementById('final-image').decode();decodes++;choose('inspection','final');}
    coverage.push({version,direction,frames:frames().map(v=>v.id),playback:false,NA:na});
   }
  }
  choose('version','R048-NW-PREFLIGHT');document.querySelector('[data-direction="NW"]').click();check(frames().length===1&&!canPlay(),'failedsingle');check(frames()[0].layers.length===5,'actualremaining5');
  choose('inspection','final');await document.getElementById('final-image').decode();decodes++;
  for(const diagnostic of frames()[0].diagnostics){choose('inspection',diagnostic.id);await document.getElementById('final-image').decode();decodes++;}
  choose('inspection','prefix-teal');
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html'),flow=doc.querySelector('#method-R048 svg.flowchart');check(!!flow,'flow');check(flow.querySelectorAll('rect[data-node-id]').length===8,'eight flownodes');
  return {status:'PASS',diagnostic_versions:3,representative_control_frames:16,representative_omitted_frames:12,NA_cells:4,failed_preflight_frames:1,actual_image_decodes:decodes,coverage,NW_complete_candidate_export:'NOT_RUN',workflow_nodes:8,live1x_quality:'UNKNOWN',owner:'NOT_REVIEWED'};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/viewer-browser.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
