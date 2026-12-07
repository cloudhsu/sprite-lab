import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/evidence/publications/DEVLOG-20261127-R025';
const baseline=JSON.parse(fs.readFileSync('sprite-layer-lab/evidence/experiments/R016/composites/R016-V002/all-frames-manifest.json','utf8'));
const expected=Object.fromEntries(baseline.frames.map(f=>[f.direction+'/'+f.frame,f.sha256]));
const sources=[];
for(const [round,groups] of [['R025',['A','V']]]){
 const report=JSON.parse(fs.readFileSync(`sprite-layer-lab/evidence/experiments/${round}/checks/geometry-report.json`,'utf8'));
 for(const group of groups)sources.push({round,group,id:round+'-'+group,sha:report.groups[group].raw_sha256});
}
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R025-'+Date.now()+'#version=R025-V&direction=SE&frame=0&inspection=R025-pair');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate(`(async()=>{
  const check=(x,m)=>{if(!x)throw Error(m)},sleep=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<100&&state.version!=='R025-V';i++)await sleep(30);
  check(state.version==='R025-V','source deep link');
  const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('guide-A-V-same-canonical-window.png'),'deep link actual pair');
  const rows=[];
  for(const source of ${JSON.stringify(sources)}){
   document.getElementById('version').value=source.id;document.getElementById('version').dispatchEvent(new Event('change'));
   document.querySelector('[data-direction="SE"]').click();
   check(frames().length===1&&frames()[0].id==='F03','only actual source frame');
   check(document.getElementById('play').disabled,'no source animation');
   const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
   check(document.getElementById('final-title').textContent.includes('來源比例失敗'),'source title');
   check(document.getElementById('composite-opacity').disabled,'no composition controls');
   check(document.getElementById('composition-record').hidden,'no fake recipe');
   check(image.naturalWidth===1254&&image.naturalHeight===1254,'raw dimensions');
   const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();
   const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
   check(hash===source.sha&&frames()[0].layers[0].sha256===hash,'raw identity');
   for(const item of frames()[0].diagnostics){select.value=item.id;select.dispatchEvent(new Event('change'));await image.decode();}
   rows.push({...source,inspections:frames()[0].diagnostics.length+1,source_only:true,playback_disabled:true});
  }
  document.getElementById('version').value='R016-V002';document.getElementById('version').dispatchEvent(new Event('change'));
  const expected=${JSON.stringify(expected)},decoded=new Map();let count=0;
  for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
   document.querySelector('[data-direction="'+direction+'"]').click();
   check(frames().length===8,'baseline eight frames');check(frames().reduce((s,f)=>s+f.duration_ms,0)===745,'timing745ms');
   for(let i=0;i<8;i++){
    document.querySelector('[data-frame="'+i+'"]').click();const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
    check(document.getElementById('final-title').textContent==='最終合成圖','baseline title');
    const frame=frames()[i],url=new URL(frame.image,location.href).href;
    if(!decoded.has(url)){const bytes=await(await fetch(url,{cache:'no-store'})).arrayBuffer();decoded.set(url,[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join(''));}
    check(decoded.get(url)===expected[direction+'/'+frame.id],'baseline identity');count++;
   }
   const played=[],start=performance.now();document.getElementById('play').click();while(performance.now()-start<1650){played.push(state.frame);await sleep(15);}document.getElementById('play').click();check(new Set(played).size===8,'baseline playback '+direction);
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  for(const round of ['R025'])check(!!doc.querySelector('#method-'+round+' svg.flowchart'),'workflow SVG '+round);
  return {status:'PASS',new_source_entries:rows,retained_baseline_frames:count,baseline_unique_urls:decoded.size,baseline_unique_content_hashes:new Set(decoded.values()).size,eight_direction_playback:true,ms_per_cycle:745,workflow_sections:doc.querySelectorAll('.method-card').length,art_acceptance:'NOT_CLAIMED'};
 })()`);
 await evaluate(`document.getElementById('version').value='R025-V';document.getElementById('version').dispatchEvent(new Event('change'));document.querySelector('[data-direction="SE"]').click();document.getElementById('inspection').value='R025-pair';document.getElementById('inspection').dispatchEvent(new Event('change'));document.getElementById('final-image').decode()`);
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/viewer-source-preview.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/viewer-browser-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
