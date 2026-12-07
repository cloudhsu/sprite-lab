import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/deliveries/R049-R050';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/workflows.html?qa=NW-final-'+Date.now()+'#method-R050');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  await document.fonts.ready;const check=(v,m)=>{if(!v)throw Error(m)},rows=[];
  for(const [id,expected] of [['R049',8],['R050',9],['L053-publication',6]]){const svg=document.querySelector('#method-'+id+' svg.flowchart'),rects=[...svg.querySelectorAll('rect[data-node-id]')],texts=[...svg.querySelectorAll('text')];check(rects.length===expected&&texts.length===expected,'nodecount '+id);const overflow=[];
   rects.forEach((rect,i)=>{const b=texts[i].getBBox(),x=+rect.getAttribute('x'),y=+rect.getAttribute('y'),w=+rect.getAttribute('width'),h=+rect.getAttribute('height');if(b.x<x+4||b.x+b.width>x+w-4||b.y<y+2||b.y+b.height>y+h-2)overflow.push(rect.dataset.nodeId);});check(!overflow.length,'overflow '+id);rows.push({id,nodes:rects.length,edges:svg.querySelectorAll('path.flow-edge').length,text_overflow:overflow});}
  const progress=await(await fetch('progress.json',{cache:'no-store'})).json(),run=progress.runs.find(v=>v.id==='R050'&&v.direction==='NW');check(!!run,'actualNWrun');const review=run.records.find(v=>v.event_id==='R050-S04-SEQUENCE-REVIEW');check(review&&review.verdict==='REVIEW'&&review.sequence_frames.length===8,'eightactualexposures');check(review.owner_review.status==='NOT_REVIEWED','ownerexplicit');
  document.querySelector('#method-R050 svg.flowchart').scrollIntoView({block:'start'});return {status:'PASS',workflow_cards:document.querySelectorAll('.method-card').length,rows,progress_round:'R050',direction:'NW',sequence_coverage:8,verdict:'REVIEW',owner:'NOT_REVIEWED'};
 }.toString()+')()');fs.writeFileSync(base+'/workflow-R050.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));fs.writeFileSync(base+'/integration-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/integration-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
