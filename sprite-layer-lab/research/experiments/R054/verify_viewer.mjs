import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';

const base='sprite-layer-lab/research/experiments/R054/checks';
const page=await openPage('http://127.0.0.1:8765/viewer/?qa=R054-'+Date.now());
const evaluate=async expression=>{
  const result=await page.call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  assert(!result.exceptionDetails,JSON.stringify(result.exceptionDetails));return result.result.value;
};
try {
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
  const report=await evaluate('('+async function(){
    const wait=ms=>new Promise(r=>setTimeout(r,ms));
    const check=(value,message)=>{if(!value)throw Error(message);};
    for(let i=0;i<200&&(!state.catalog);i++)await wait(30);
    check(state.version==='R051-INTEGRATED','default main must remain R051');
    const rows=[];
    for(const version of ['R054-CONTROL','R054-CANDIDATE']){
      const select=document.getElementById('version');select.value=version;select.dispatchEvent(new Event('change'));
      document.querySelector('[data-direction="S"]').click();
      check(state.version===version&&state.direction==='S'&&frames().length===8,'actual version/direction/frames');
      check(frames().map(f=>f.duration_ms).join(',')==='90,90,140,65,65,95,110,90','nonuniform timing');
      selectFrame(1);await document.getElementById('final-image').decode();
      check(document.getElementById('final-image').naturalWidth===1254,'native image');
      check(document.querySelectorAll('#layers .layer-card').length===6,'actual six-layer recipe');
      for(const item of frames()[1].sources){const response=await fetch(item.path,{cache:'no-store'});check(response.ok,'missing source '+item.path);}
      await updateMotionReference(currentVersion(),frames()[1],frames()[0]);
      const line=document.querySelector('svg.motion-reference-overlay line');
      check(line&&+line.getAttribute('y1')===frames()[1].motion_reference.ground_y,'ground from actual frame');
      stop();selectFrame(0);document.getElementById('speed').value='1';
      const originalSelect=selectFrame;const trace=[0];
      selectFrame=function(...args){const result=originalSelect(...args);if(state.playing)trace.push(state.frame);return result;};
      const started=performance.now();document.getElementById('play').click();
      for(let i=0;i<250&&state.playing;i++)await wait(10);
      const elapsed=performance.now()-started;selectFrame=originalSelect;
      check(!state.playing&&state.frame===7,'single playback stops at F08');
      check(trace.join(',')==='0,1,2,3,4,5,6,7','playback phase order');
      check(Math.abs(elapsed-745)<250,'browser playback elapsed');
      rows.push({version,frames:8,layers:6,ground:'PASS',playback_order:trace,browser_elapsed_ms:elapsed});
    }
    return {status:'PASS',rows,subjective_1x:'UNKNOWN',owner_review:'NOT_REVIEWED'};
  }.toString()+')()');
  fs.writeFileSync(base+'/viewer-desktop.png',Buffer.from((await page.call('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  report.mobile_no_horizontal_overflow=await evaluate('document.documentElement.scrollWidth<=innerWidth');
  assert(report.mobile_no_horizontal_overflow);
  fs.writeFileSync(base+'/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
} finally {await page.close();}

const reader=await openPage('http://127.0.0.1:8765/devlogs/?qa=L057-'+Date.now());
try {
  const response=await reader.call('Runtime.evaluate',{expression:'('+async function(){
    const s=stories.find(x=>x.number===57);if(!s||s.status!=='draft')throw Error('L057 must be draft');
    const search=document.getElementById('search');search.value='單獨疊好了';search.dispatchEvent(new Event('input'));
    const visible=[...document.querySelectorAll('.topic')].filter(e=>!e.hidden);
    if(visible.length!==1||visible[0].dataset.number!=='57')throw Error('search projection');
    visible[0].open=true;
    for(const image of visible[0].querySelectorAll('img'))await image.decode();
    let copied=null;Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copied=t;}},configurable:true});
    visible[0].querySelector('[data-copy="57-thread-0"]').click();await new Promise(r=>setTimeout(r,30));
    if(copied!==s.threads[0]||!copied.startsWith('1/3 單獨疊好的手臂'))throw Error('copy hook first');
    return {status:'PASS',story:57,images:visible[0].querySelectorAll('img').length,copy_exact:true,search:true,publication:'draft'};
  }.toString()+')()',awaitPromise:true,returnByValue:true});
  assert(!response.exceptionDetails,JSON.stringify(response.exceptionDetails));
  fs.writeFileSync(base+'/reader-browser.json',JSON.stringify(response.result.value,null,2)+'\n');console.log(JSON.stringify(response.result.value));
} finally {await reader.close();}
