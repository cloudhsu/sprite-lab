import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/evidence/experiments/R029';
const hash=data=>crypto.createHash('sha256').update(data).digest('hex');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const before=read(base+'/checks/catalog-before-R029.json'),current=read('sprite-layer-lab/viewer/catalog.json');
const oldProjection={...current,versions:current.versions.filter(v=>!v.id.startsWith('R029-'))};assert.deepEqual(oldProjection,before);
const raw=read(base+'/checks/geometry-report.json');
const baseline=current.versions.find(v=>v.id==='R016-V002');
const expected=read('sprite-layer-lab/evidence/experiments/R016/composites/R016-V002/all-frames-manifest.json');
let count=0;const content=new Set();
for(const [direction,data] of Object.entries(baseline.directions)){
 assert.equal(data.frames.length,8);assert.equal(data.frames.reduce((s,f)=>s+f.duration_ms,0),745);
 for(const frame of data.frames){
  const p=path.resolve('sprite-layer-lab/viewer',frame.image),digest=hash(fs.readFileSync(p));
  assert.equal(digest,expected.frames.find(f=>f.direction===direction&&f.frame===frame.id).sha256);content.add(digest);count++;
 }
}
assert.equal(count,64);assert.equal(content.size,56);
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R029-'+Date.now()+'#version=R029-B&direction=SE&frame=0&inspection=R029-points');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const sources=Object.entries(raw.groups).map(([group,row])=>({group,id:'R029-'+group,sha:row.raw_sha256,state:row.source_verdict_from_review,scale_state:row.scale_verdict}));
 const browser=await evaluate(`(async()=>{
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<100&&state.version!=='R029-B';i++)await pause(30);
  check(state.version==='R029-B','deep link version');const image=document.getElementById('final-image');await image.decode();
  check(image.src.endsWith('B-actual-points-canonical.png'),'actual marker deep link');const rows=[];
  for(const s of ${JSON.stringify(sources)}){
   const version=document.getElementById('version');version.value=s.id;version.dispatchEvent(new Event('change'));
   document.querySelector('[data-direction="SE"]').click();check(frames().length===1&&frames()[0].source_only,'single source');
   const select=document.getElementById('inspection');select.value='final';select.dispatchEvent(new Event('change'));await image.decode();
   check(document.getElementById('final-title').textContent.includes('原生完整武器'),'not a character title');
   check(document.getElementById('play').disabled&&document.getElementById('composite-opacity').disabled,'source playback/composition disabled');
   check(document.getElementById('composition-record').hidden,'no fake recipe');check(frames()[0].verdict===s.state,'FAIL versus UNKNOWN retained');
   check(image.naturalWidth===1254&&image.naturalHeight===1254,'native size');
   const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();
   const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');check(digest===s.sha,'exact raw');
   for(const d of frames()[0].diagnostics){select.value=d.id;select.dispatchEvent(new Event('change'));await image.decode();}
   const contract=frames()[0].sources.find(x=>x.label.startsWith('執行契約'));check(contract.label==='執行契約 v1'&&contract.path.endsWith('trial-v1.json'),'contract label');
   rows.push({...s,inspections:frames()[0].diagnostics.length+1,all_images_decoded:true,handedness:'NOT_APPLICABLE_WEAPON'});
  }
  const html=await(await fetch('workflows.html',{cache:'no-store'})).text(),doc=new DOMParser().parseFromString(html,'text/html');
  check(!!doc.querySelector('#method-R029 svg.flowchart'),'R029 flow SVG');
  document.getElementById('version').value='R016-V002';document.getElementById('version').dispatchEvent(new Event('change'));
  document.querySelector('[data-direction="NW"]').click();check(frames().length===8,'baseline selection');
  document.getElementById('inspection').value='final';document.getElementById('inspection').dispatchEvent(new Event('change'));await image.decode();
  check(document.getElementById('final-title').textContent==='最終合成圖','retained baseline title');
  return {status:'PASS',new_source_entries:rows,workflow_sources:doc.querySelectorAll('.method-card').length,old_baseline_selection:true,new_animation:'NOT_CREATED',art_acceptance:'NOT_CLAIMED'};
 })()`);
 await evaluate(`document.getElementById('version').value='R029-B';document.getElementById('version').dispatchEvent(new Event('change'));document.querySelector('[data-direction="SE"]').click();document.getElementById('inspection').value='R029-points';document.getElementById('inspection').dispatchEvent(new Event('change'));document.getElementById('final-image').decode()`);
 const screenshot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/checks/viewer-source.png',Buffer.from(screenshot.data,'base64'));
 const result={...browser,prior_catalog_versions_identical:before.versions.length,baseline_frame_hashes_unchanged:count,baseline_unique_hashes:content.size,
  baseline_timing745ms:true,prior_all_direction_playback:'Verified in preceding R026/R027 stage; viewer code and all old catalog values unchanged, not re-run as new animation evidence'};
 fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n');throw e;}finally{await close();}
