import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/devlogs/?qa=X001-A02-'+Date.now());let timer;
try{
  const r=await Promise.race([page.call('Runtime.evaluate',{expression:'('+async function(){
    const s=stories.find(s=>s.number===1);if(s.status!=='draft')throw Error('draft required');
    if(!s.facebook.includes('沒有單獨改色盤')||!s.threads[0].includes('下一輪只換色盤'))throw Error('causal claim correction');
    const search=document.getElementById('search');search.value='衣服';search.dispatchEvent(new Event('input'));
    const topic=document.querySelector('.topic[data-number="1"]');if(topic.hidden)throw Error('search');topic.open=true;
    const rows=[];
    for(const [i,im] of [...topic.querySelectorAll('img')].entries()){
      im.loading='eager';await im.decode();if(im.naturalWidth!==1080||im.naturalHeight!==1350)throw Error('dimensions');
      const res=await fetch(im.src,{cache:'no-store'});if(!res.ok)throw Error('card HTTP');
      const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await res.arrayBuffer()))].map(n=>n.toString(16).padStart(2,'0')).join('');
      if(sha!==s.images[i].sha256)throw Error('current A02 card bytes');rows.push(sha);
    }
    if(rows.length!==6)throw Error('six cards');let copied='';
    Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copied=t;}},configurable:true});
    for(let i=0;i<3;i++){topic.querySelector('[data-copy="1-thread-'+i+'"]').click();await new Promise(r=>setTimeout(r,20));if(copied!==s.threads[i])throw Error('copy');}
    return {status:'PASS',revision:'DRAFT-A02',cards:rows,exact_copy:3,publication_status:'draft',owner_review:'NOT_REVIEWED'};
  }.toString()+')()',awaitPromise:true,returnByValue:true}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('browser timeout')),15000);})]);
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));
  fs.writeFileSync('sprite-pixel-lab/research/experiments/R001/checks/devlog-browser-A02.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({status:'PASS',revision:'DRAFT-A02',cards:6,copy:3}));
}finally{clearTimeout(timer);await page.close();}
