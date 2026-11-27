import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/evidence/experiments/R017/checks';
const source=JSON.parse(fs.readFileSync('sprite-layer-lab/evidence/experiments/R016/composites/R016-V002/all-frames-manifest.json','utf8'));
const expected=Object.fromEntries(source.frames.map(f=>[f.direction+'/'+f.frame,f.sha256]));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/#version=R017-DIAG&direction=S&frame=1&inspection=R017-protection');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const result=await evaluate(`(async()=>{
  const check=(x,m)=>{if(!x)throw Error(m)},sleep=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<100&&state.version!=='R017-DIAG';i++)await sleep(40);
  check(state.version==='R017-DIAG','version');
  const version=currentVersion(),baseline=state.catalog.versions.find(v=>v.id==='R016-V002'),hashes=${JSON.stringify(expected)},seen=[],decoded=new Map();let inspections=0;
  const protectedImage=document.getElementById('final-image');await protectedImage.decode();
  check(protectedImage.src.endsWith('S-F02-blade-protection-v2.png'),'deep linked protection');
  for(const d of ['N','NE','E','SE','S','SW','W','NW']){
   document.querySelector('[data-direction="'+d+'"]').click();
   const frames=version.directions[d].frames;check(frames.length===8,'eight '+d);check(frames.reduce((s,f)=>s+f.duration_ms,0)===745,'duration '+d);
   for(let i=0;i<8;i++){
    check(frames[i].image===baseline.directions[d].frames[i].image,'retained source '+d+'/'+i);
    document.querySelector('[data-frame="'+i+'"]').click();
    const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));
    await protectedImage.decode();check(protectedImage.naturalWidth===1254,'native width');
    const url=new URL(frames[i].image,location.href).href;
    if(!decoded.has(url)){const bytes=await(await fetch(url,{cache:'no-store'})).arrayBuffer();const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');decoded.set(url,sha);}
    check(decoded.get(url)===hashes[d+'/'+frames[i].id],'source SHA '+d+'/'+frames[i].id);
    for(const item of frames[i].diagnostics.filter(x=>x.id.startsWith('R017-'))){select.value=item.id;select.dispatchEvent(new Event('change'));await protectedImage.decode();inspections++;}
    seen.push(d+'/'+frames[i].id);
   }
   const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));
   const playback=[];const start=performance.now();document.getElementById('play').click();
   while(performance.now()-start<1650){playback.push(state.frame);await sleep(15);}
   document.getElementById('play').click();check(new Set(playback).size===8,'playback coverage '+d);
  }
  return {status:'PASS',version:state.version,retained_frames:seen.length,source_hashes_verified:seen.length,unique_urls_hashed:decoded.size,new_diagnostics_decoded:inspections,eight_direction_playback:true,total_ms_per_cycle:745,art_acceptance:'NOT_CLAIMED'};
 })()`);
 fs.writeFileSync(base+'/viewer-browser.json',JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify(result));
}finally{await close();}
