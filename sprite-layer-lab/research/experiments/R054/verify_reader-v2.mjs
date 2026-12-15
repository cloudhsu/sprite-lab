import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8765/devlogs/?qa=R054-reader-v2-'+Date.now());
try {
  const response=await Promise.race([
    page.call('Runtime.evaluate',{expression:'('+async function(){
      const s=stories.find(x=>x.number===57);if(!s||s.status!=='draft')throw Error('L057 must be draft');
      const q=document.getElementById('search');q.value='單獨疊好了';q.dispatchEvent(new Event('input'));
      const visible=[...document.querySelectorAll('.topic')].filter(e=>!e.hidden);
      if(visible.length!==1||visible[0].dataset.number!=='57')throw Error('search projection');
      visible[0].open=true;visible[0].scrollIntoView();
      const images=[...visible[0].querySelectorAll('img')];
      for(const image of images)image.loading='eager';
      const decoded=await Promise.race([
        Promise.all(images.map(async im=>{await im.decode();return [im.naturalWidth,im.naturalHeight];})),
        new Promise((_,reject)=>setTimeout(()=>reject(Error('image decode timeout')),8000))
      ]);
      if(decoded.length!==6||decoded.some(x=>x.join(',')!=='1080,1350'))throw Error('six real cards');
      let copied=null;Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{copied=text;}},configurable:true});
      visible[0].querySelector('[data-copy="57-thread-0"]').click();await new Promise(r=>setTimeout(r,30));
      if(copied!==s.threads[0]||!copied.startsWith('1/3 單獨疊好的手臂'))throw Error('copy hook first');
      const workflow=await (await fetch('/viewer/workflows.html',{cache:'no-store'})).text();
      const doc=new DOMParser().parseFromString(workflow,'text/html');
      if(!doc.querySelector('#method-R054 svg.flowchart'))throw Error('registered workflow chart missing');
      return {status:'PASS',story:57,images:decoded,copy_exact:true,search:true,publication:'draft',workflow_chart:true};
    }.toString()+')()',awaitPromise:true,returnByValue:true}),
    new Promise((_,reject)=>setTimeout(()=>reject(Error('bounded reader evaluation timeout')),20000))
  ]);
  assert(!response.exceptionDetails,JSON.stringify(response.exceptionDetails));
  const target='sprite-layer-lab/research/experiments/R054/checks/reader-browser.json';
  fs.writeFileSync(target,JSON.stringify(response.result.value,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify(response.result.value));
} finally {await page.close();}
