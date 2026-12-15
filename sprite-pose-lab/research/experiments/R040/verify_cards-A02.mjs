import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8767/devlogs/?qa=P018-A02-'+Date.now());
let timer;
try {
  const response=await Promise.race([
    page.call('Runtime.evaluate',{expression:'('+async function(){
      const story=stories.find(s=>s.number===18);if(story.status!=='draft')throw Error('P018 draft required');
      const search=document.getElementById('search');search.value='肘彎了';search.dispatchEvent(new Event('input'));
      const topic=document.querySelector('.topic[data-number="18"]');topic.open=true;topic.scrollIntoView();
      const images=[...topic.querySelectorAll('img')];for(const image of images)image.loading='eager';
      const rows=[];
      for(let i=0;i<images.length;i++){
        await images[i].decode();if(images[i].naturalWidth!==1080||images[i].naturalHeight!==1350)throw Error('card size');
        const response=await fetch(images[i].src,{cache:'no-store'});if(!response.ok)throw Error('card response');
        const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');
        if(digest!==story.images[i].sha256)throw Error('current A02 card bytes');rows.push({file:story.images[i].file,sha256:digest});
      }
      if(rows.length!==6)throw Error('six cards');
      return {status:'PASS',publication_status:'draft',revision:'DRAFT-A02',cards:rows,raw_generation_added:0};
    }.toString()+')()',awaitPromise:true,returnByValue:true}),
    new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('bounded card verification timeout')),15000);})
  ]);
  assert(!response.exceptionDetails,JSON.stringify(response.exceptionDetails));
  fs.writeFileSync('sprite-pose-lab/research/experiments/R040/checks/devlog-reader-A02.json',JSON.stringify(response.result.value,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({status:response.result.value.status,card_hashes:response.result.value.cards.length,publication_status:'draft'}));
}finally{clearTimeout(timer);await page.close();}
