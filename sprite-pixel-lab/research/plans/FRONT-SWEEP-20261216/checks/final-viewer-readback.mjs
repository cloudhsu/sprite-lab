import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/viewer/?sweep-final='+Date.now()+'#experiment=R019');
try{
 const r=await page.call('Runtime.evaluate',{expression:'('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m);};
  for(let i=0;i<120&&!window.spriteReviewApp;i++)await new Promise(r=>setTimeout(r,30));
  const app=window.spriteReviewApp;check(app,'viewer ready');const flows=[];
  for(const n of [14,15,16,17,18,19,20]){
   const id='R'+String(n).padStart(3,'0');await app.selectCase(id);
   const c=app.catalog.cases.find(c=>c.id===id),shown=[...document.querySelectorAll('#case-flow li')].map(e=>e.textContent);
   check(JSON.stringify(shown)===JSON.stringify(c.flow)&&shown.length===4,'actual per-factor flow '+id);
   check(app.displayed.every(a=>a.status==='NOT_REVIEWED'),'no inherited art approval '+id);flows.push({id,shown});
  }
  const paths=new Set();for(const c of app.catalog.cases){
   for(const p of Object.values(c.links))paths.add(p);
   for(const panels of [c.panels,...c.choices.map(v=>v.panels)])for(const a of panels){paths.add(a.path);for(const p of Object.values(a.links||{}))paths.add(p);for(const p of Object.values(a.stages||{}))paths.add(p);}
  }
  for(const path of paths)check((await fetch(path,{cache:'no-store'})).ok,'final link exists '+path);
  await app.selectCase('R020');await app.update({variant:'1-raw'});
  const dimensions=[...document.querySelectorAll('#comparison canvas')].map(c=>[c.width,c.height]);
  check(JSON.stringify(dimensions)==='[[1122,1402],[1254,1254]]','raw dimensions retained, no 128-square disguise');
  await app.selectCase('R013');await app.update({variant:'2-BOX'});
  check(app.displayed[1].status==='PREFERRED','B02 preference retained');
  check(app.catalog.cases.find(c=>c.id==='baseline').panels.every(p=>p.owner_status==='ACCEPTED'),'old baseline acceptance retained');
  return {status:'PASS',flows,uniqueFlows:new Set(flows.map(f=>JSON.stringify(f.shown))).size,
   localLinks:paths.size,raw_dimensions:dimensions,old_preference_retained:true,cases:app.catalog.cases.length};
 }.toString()+')()',awaitPromise:true,returnByValue:true});
 assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));assert.equal(r.result.value.uniqueFlows,7);
 fs.writeFileSync('sprite-pixel-lab/research/plans/FRONT-SWEEP-20261216/checks/final-viewer-readback.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});
 console.log(JSON.stringify(r.result.value));
}finally{await page.close();}
