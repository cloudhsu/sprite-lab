import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-pose-lab/research/experiments/R040/checks';fs.mkdirSync(base,{recursive:true});
const bounded=(promise,ms)=>{let timer;return Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('bounded browser wait expired')),ms);})]).finally(()=>clearTimeout(timer));};
const page=await openPage('http://127.0.0.1:8767/viewer/?models=R040&case=W-F01&qa='+Date.now());
const evaluate=async expression=>{
  const r=await bounded(page.call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true}),20000);
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;
};
try {
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  const result=await evaluate('('+async function(){
    const wait=ms=>new Promise(r=>setTimeout(r,ms)),check=(v,m)=>{if(!v)throw Error(m);};
    const section=document.getElementById('model-comparison');
    for(let i=0;i<160&&section?.dataset.ready!=='true';i++)await wait(30);
    check(section?.dataset.ready==='true'&&section.open,'actual static section ready/open');
    const data=await(await fetch('model-comparison.json',{cache:'no-store'})).json(),rows=[];
    const initialVersion=document.getElementById('version').value;
    for(const c of data.cases)for(let take=1;take<=3;take++){
      const choose=(id,value)=>{const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change'));};
      choose('model-case',c.id);choose('model-take',String(take));
      const panels=[...section.querySelectorAll('#model-panels .panel')];check(panels.length===2,'two model panels');
      for(const panel of panels){
        const expected=c.candidates.find(r=>r.model===panel.dataset.model&&r.replicate===take),image=panel.querySelector('img');
        await image.decode();check(image.naturalWidth===1024&&image.naturalHeight===1024,'native image dimensions');
        check(image.dataset.sha256===expected.sha256,'bound candidate hash metadata');
        const response=await fetch(image.src,{cache:'no-store'});check(response.ok,'raw fetch');
        const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');
        check(digest===expected.sha256,'actual served raw hash');
        check(panel.textContent.includes('作者尚未驗收')&&panel.textContent.includes(expected.elapsed_seconds.toFixed(3)),'timing/owner label');
        rows.push({case:c.id,take,model:expected.model,raw_sha256:digest});
      }
    }
    check(document.getElementById('version').value===initialVersion,'static selection must not change action version');
    check(section.querySelectorAll('svg').length===0,'no invented ground overlay on this static comparison');
    check(window.poseViewer.production.clips.length===64,'existing production denominator');
    const old=window.poseViewer.versions.find(v=>v.id==='ATLAS-V002');
    check(old.directions.SE.frames.length===8,'old SE animation preserved');
    check(old.directions.SE.frames.reduce((n,f)=>n+f.duration_ms,0)===745,'old animation timing preserved');
    const workflow=await(await fetch('workflows.html',{cache:'no-store'})).text();
    check(new DOMParser().parseFromString(workflow,'text/html').querySelector('#method-POSE-R040 svg.flowchart'),'workflow chart');
    return {status:'PASS',served_raws:rows.length,rows,static_not_animation:true,legacy_animation:'8 phases / 745 ms retained',owner_review:'NOT_REVIEWED'};
  }.toString()+')()');
  fs.writeFileSync(base+'/model-viewer-desktop.png',Buffer.from((await page.call('Page.captureScreenshot',{format:'png'})).data,'base64'),{flag:'wx'});
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  result.mobile_no_horizontal_overflow=await evaluate('document.documentElement.scrollWidth<=innerWidth');assert(result.mobile_no_horizontal_overflow);
  fs.writeFileSync(base+'/model-viewer-browser.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({status:result.status,served_raws:result.served_raws,mobile:result.mobile_no_horizontal_overflow}));
}catch(error){fs.writeFileSync(base+'/model-viewer-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n',{flag:'wx'});throw error;}
finally{await page.close();}

const reader=await openPage('http://127.0.0.1:8767/devlogs/?qa=P018-'+Date.now());
try {
  const response=await bounded(reader.call('Runtime.evaluate',{expression:'('+async function(){
    const s=stories.find(x=>x.number===18);if(!s||s.status!=='draft')throw Error('P018 draft');
    const search=document.getElementById('search');search.value='肘彎了';search.dispatchEvent(new Event('input'));
    const found=[...document.querySelectorAll('.topic')].filter(e=>!e.hidden);if(found.length!==1||found[0].dataset.number!=='18')throw Error('search');
    const topic=found[0];topic.open=true;topic.scrollIntoView();
    const images=[...topic.querySelectorAll('img')];for(const image of images)image.loading='eager';
    await Promise.all(images.map(image=>image.decode()));
    if(images.length!==6||images.some(i=>i.naturalWidth!==1080||i.naturalHeight!==1350))throw Error('six cards');
    let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{copied=text;}},configurable:true});
    for(let i=0;i<3;i++){topic.querySelector('[data-copy="18-thread-'+i+'"]').click();await new Promise(r=>setTimeout(r,20));if(copied!==s.threads[i])throw Error('copy exact');}
    if(!s.threads[0].startsWith('1/3 肘彎了'))throw Error('hook-first format');
    return {status:'PASS',post:'P018',images:6,search:true,threads_copy_exact:3,status:'draft',owner_review:'NOT_REVIEWED'};
  }.toString()+')()',awaitPromise:true,returnByValue:true}),20000);
  assert(!response.exceptionDetails,JSON.stringify(response.exceptionDetails));
  fs.writeFileSync(base+'/devlog-reader-browser.json',JSON.stringify(response.result.value,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(response.result.value));
}finally{await reader.close();}
