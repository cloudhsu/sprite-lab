import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/decisions/R031-PROGRESS-REFRESH';
const data=JSON.parse(fs.readFileSync('sprite-layer-lab/viewer/progress.json','utf8'));
assert.equal(data.warnings.length,0);
for(const id of ['R030','R031'])assert(data.runs.some(r=>r.id===id));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa='+Date.now()+'&view=progress&action=atk01&direction=SE&run=R031&frame=F03&stage=generate');
try{
 const result=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<300&&!document.querySelector('#progress-run option[value="R031"]');i++)await pause(50);
  check(!document.getElementById('progress-view').hidden,'visible progress tab');
  const select=(id,v)=>{const el=document.getElementById(id);el.value=v;el.dispatchEvent(new Event('change'));};
  const rows=[];
  for(const id of ['R030','R031']){
   select('progress-run',id);select('progress-frame','F03');
   check(document.getElementById('progress-run').value===id,'run selected '+id);
   document.querySelector('[data-stage="generate"]').click();
   const status=document.getElementById('progress-stage-status').textContent;
   check(status.includes('已執行'),'generation done '+id);
   const images=[...document.querySelectorAll('#progress-artifacts img')];check(images.length>0,'raw artifact visible '+id);
   for(const image of images){image.loading='eager';await image.decode();}
   check(document.getElementById('progress-owner').textContent.includes('未審閱'),'owner remains unreviewed');
   const journal=[...document.querySelectorAll('#progress-journal .progress-journal-row')];check(journal.length>=6,'event history '+id);
   document.querySelector('[data-stage="compose"]').click();
   check(document.getElementById('progress-stage-status').textContent.includes('未開始'),'no fake composition '+id);
   rows.push({id,actual_run_selected:true,generation_status:status,decoded_stage_images:images.length,journal_rows:journal.length,composition_not_started:true,owner_unreviewed:true});
  }
  return {status:'PASS',actual_progress_tab:true,runs:rows};
 })()`});
 assert(!result.exceptionDetails,JSON.stringify(result.exceptionDetails));
 const value=result.result.value;
 const shot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(base+'/actual-progress.png',Buffer.from(shot.data,'base64'));
 fs.writeFileSync(base+'/browser.json',JSON.stringify({...value,total_runs:data.runs.length,integrity_warnings:0,not_claimed:'Historical IN_PROGRESS records do not prove the live page was refreshed at those past times.'},null,2)+'\n');
 console.log(JSON.stringify(value));
}finally{await close();}
