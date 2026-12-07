import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/deliveries/R048';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/workflows.html?qa=R048-final-'+Date.now()+'#method-R048');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  await document.fonts.ready;const check=(v,m)=>{if(!v)throw Error(m)},rows=[];
  for(const [id,expected] of [['R048',8],['L052-publication',6]]){
   const card=document.getElementById('method-'+id),svg=card.querySelector('svg.flowchart'),rects=[...svg.querySelectorAll('rect[data-node-id]')],texts=[...svg.querySelectorAll('text')];check(rects.length===expected&&texts.length===expected,'nodecount '+id);
   const overflow=[];rects.forEach((rect,i)=>{const b=texts[i].getBBox(),x=+rect.getAttribute('x'),y=+rect.getAttribute('y'),w=+rect.getAttribute('width'),h=+rect.getAttribute('height');if(b.x<x+4||b.x+b.width>x+w-4||b.y<y+2||b.y+b.height>y+h-2)overflow.push(rect.dataset.nodeId);});check(!overflow.length,'textoverflow '+id);
   rows.push({id,nodes:rects.length,edges:svg.querySelectorAll('path.flow-edge').length,text_overflow:overflow});
  }
  const progress=await(await fetch('progress.json',{cache:'no-store'})).json();const run=progress.runs.find(v=>v.id==='R048'&&v.direction==='NW');check(!!run,'actualNWrun');const stop=run.records.find(v=>v.event_id==='R048-S04-STOP-NW-F07');check(stop&&stop.verdict==='FAIL'&&stop.frame==='F07','actualfailedstage');check(stop.owner_review.status==='NOT_REVIEWED','ownerexplicit');
  document.querySelector('#method-R048 svg.flowchart').scrollIntoView({block:'start'});
  return {status:'PASS',workflow_cards:document.querySelectorAll('.method-card').length,rows,progress_round:'R048',blocking_frame:'NW/F07',preflight_verdict:'FAIL',owner_review:'NOT_REVIEWED',NW_new_animation:'NOT_RUN'};
 }.toString()+')()');
 fs.writeFileSync(base+'/workflow-R048.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 fs.writeFileSync(base+'/integration-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}catch(e){fs.writeFileSync(base+'/integration-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
