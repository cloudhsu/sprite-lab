import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/evidence/publications/DEVLOG-20261127-R022';
const source=JSON.parse(fs.readFileSync('sprite-layer-lab/evidence/experiments/R016/composites/R016-V002/all-frames-manifest.json','utf8'));
const expected=Object.fromEntries(source.frames.map(f=>[f.direction+'/'+f.frame,f.sha256]));
const raw={A:'ec71fa7aab03ba5a2fe49491844800d66467cf6883fe6ed7531986d69c1c33a8',B:'ae67bae15d291cba97d4a9c4bbf938b93848b6b2d5ca108734790fbb623e55f1'};
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R022-'+Date.now()+'#version=R022-B&direction=SE&frame=0&inspection=R022-pair');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate(`(async()=>{
  const check=(x,m)=>{if(!x)throw Error(m)},sleep=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<100&&state.version!=='R022-B';i++)await sleep(30);
  check(state.version==='R022-B','source deep link');
  const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('guide-A-B-same-window.png'),'pair inspection deep link');
  const rows=[],hashes=${JSON.stringify(raw)};
  for(const group of ['A','B']){
   document.getElementById('version').value='R022-'+group;document.getElementById('version').dispatchEvent(new Event('change'));
   document.querySelector('[data-direction="SE"]').click();
   check(frames().length===1&&frames()[0].id==='F03','only actual source frame');
   check(document.getElementById('play').disabled,'no source animation');
   const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
   check(document.getElementById('final-title').textContent.includes('來源失敗'),'source title cannot say final composite');
   check(document.getElementById('composite-opacity').disabled,'no final composition controls for raw source');
   check(document.getElementById('composition-record').hidden,'no fake composition recipe');
   check(image.naturalWidth===1254&&image.naturalHeight===1254,'raw dimensions');
   const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();
   const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
   check(sha===hashes[group]&&frames()[0].layers[0].sha256===sha,'source identity');
   for(const item of frames()[0].diagnostics){select.value=item.id;select.dispatchEvent(new Event('change'));await image.decode();}
   rows.push({group,raw_hash:sha,inspections:frames()[0].diagnostics.length,source_only:true,playback_disabled:true});
  }
  document.getElementById('version').value='R016-V002';document.getElementById('version').dispatchEvent(new Event('change'));
  const version=currentVersion(),expected=${JSON.stringify(expected)},decoded=new Map();let count=0;
  for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
   document.querySelector('[data-direction="'+direction+'"]').click();
   check(frames().length===8,'baseline eight frames');check(frames().reduce((s,f)=>s+f.duration_ms,0)===745,'nonuniform745ms');
   for(let i=0;i<8;i++){
    document.querySelector('[data-frame="'+i+'"]').click();const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
    check(document.getElementById('final-title').textContent==='最終合成圖','baseline title preserved');
    const frame=frames()[i],url=new URL(frame.image,location.href).href;
    if(!decoded.has(url)){const bytes=await(await fetch(url,{cache:'no-store'})).arrayBuffer();decoded.set(url,[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join(''));}
    check(decoded.get(url)===expected[direction+'/'+frame.id],'baseline raw bytes preserved');count++;
   }
   const played=[];const start=performance.now();document.getElementById('play').click();while(performance.now()-start<1650){played.push(state.frame);await sleep(15);}document.getElementById('play').click();check(new Set(played).size===8,'baseline playback '+direction);
  }
  const body=await(await fetch('workflows.html',{cache:'no-store'})).text();const doc=new DOMParser().parseFromString(body,'text/html');
  check(!!doc.querySelector('#method-R022 svg.flowchart'),'R022 workflow SVG');
  return {status:'PASS',new_source_entries:rows,retained_baseline_frames:count,baseline_unique_urls:decoded.size,baseline_unique_content_hashes:new Set(decoded.values()).size,eight_direction_playback:true,ms_per_cycle:745,workflow_sections:doc.querySelectorAll('.method-card').length,art_acceptance:'NOT_CLAIMED'};
 })()`);
 await evaluate(`document.getElementById('version').value='R022-B';document.getElementById('version').dispatchEvent(new Event('change'));document.querySelector('[data-direction="SE"]').click();document.getElementById('inspection').value='R022-pair';document.getElementById('inspection').dispatchEvent(new Event('change'));document.getElementById('final-image').decode()`);
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/viewer-source-preview.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/viewer-browser-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
