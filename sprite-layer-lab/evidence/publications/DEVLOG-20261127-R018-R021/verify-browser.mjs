import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/evidence/publications/DEVLOG-20261127-R018-R021';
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
 const partial=await evaluate(`(async()=>{
  const check=(x,m)=>{if(!x)throw Error(m)},rows=[];
  for(const [id,count] of [['R018-B',3],['R019-B',1],['R020-B',1],['R021-C',1]]){
   document.getElementById('version').value=id;document.getElementById('version').dispatchEvent(new Event('change'));
   check(state.version===id,'partial version');check(frames().length===count,'partial count');check(document.getElementById('play').disabled,'do not present partial frames as full animation');
   for(let i=0;i<count;i++){
    document.querySelector('[data-frame="'+i+'"]').click();const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await document.getElementById('final-image').decode();
    const frame=frames()[i],record=await(await fetch(new URL(frame.composition_record,location.href),{cache:'no-store'})).json(),bytes=await(await fetch(new URL(frame.image,location.href),{cache:'no-store'})).arrayBuffer();
    const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');check(record.final_sha256===sha,'actual candidate output hash');check(record.layers.length===frame.layers.length,'current layer list');
    const baseline=state.catalog.versions.find(v=>v.id==='R016-V002').directions.NW.frames.find(f=>f.id===frame.id);check(frame.scene_mesh===baseline.scene_mesh,'phase-specific3D');
    for(const item of frame.diagnostics.slice(0,id==='R021-C'?4:2)){select.value=item.id;select.dispatchEvent(new Event('change'));await document.getElementById('final-image').decode();}
    rows.push({version:id,frame:frame.id,output_hash_matches:true,phase_mesh_retained:true,playback_disabled:true});
   }
  }return rows;
 })()`);
 const workflow=await evaluate(`(async()=>{const body=await(await fetch('workflows.html',{cache:'no-store'})).text();const doc=new DOMParser().parseFromString(body,'text/html');for(const id of ['R018','R019','R020','R021']){const section=doc.getElementById('method-'+id);if(!section||!section.querySelector('svg.flowchart'))throw Error('Missing workflow diagram '+id);}return {sections:doc.querySelectorAll('.method-card').length,new_workflow_diagrams:4};})()`);
 result.partial_rejected_versions=partial;result.workflow=workflow;
 fs.writeFileSync(base+'/viewer-browser.json',JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify(result));
}finally{await close();}
