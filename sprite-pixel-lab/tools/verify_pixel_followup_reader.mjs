import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/devlogs/?followups='+Date.now());
const output=process.argv[2]||'sprite-pixel-lab/research/ui/REVIEW-20261216/checks/devlog-reader.json';
const numbers=process.argv[3]?process.argv[3].split(',').map(Number):[8,9];
try{
  const r=await page.call('Runtime.evaluate',{expression:'('+async function(numbers){
    const check=(v,m)=>{if(!v)throw Error(m);},results=[];let copied='';
    Object.defineProperty(navigator,'clipboard',{value:{writeText:async value=>{copied=value;}},configurable:true});
    for(const number of numbers){
      const s=stories.find(s=>s.number===number);check(s&&s.status==='draft','new article remains draft');const topic=document.querySelector('.topic[data-number="'+number+'"]');topic.open=true;
      const boxes=[...topic.querySelectorAll('input[data-platform]')];check(boxes.length===3&&boxes.every(b=>!b.checked),'three unpublished platforms');
      const hashes=[];for(const [i,img]of [...topic.querySelectorAll('img')].entries()){
        img.loading='eager';await img.decode();check(img.naturalWidth===1080&&img.naturalHeight===1350,'card dimensions');const res=await fetch(img.src,{cache:'no-store'}),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await res.arrayBuffer()))].map(v=>v.toString(16).padStart(2,'0')).join('');check(hash===s.images[i].sha256,'actual current image bytes');hashes.push(hash);
      }
      check(hashes.length===6,'six current cards');
      for(const [key,value]of [['fb',s.facebook],...s.threads.map((t,i)=>['thread-'+i,t]),['ig',s.instagram]]){
        copied='';topic.querySelector('[data-copy="'+number+'-'+key+'"]').click();for(let i=0;i<50&&!copied;i++)await new Promise(r=>setTimeout(r,10));check(copied===value,'exact copy '+number+' '+key);
      }
      const input=document.getElementById('search');input.value=s.title;input.dispatchEvent(new Event('input'));check(!topic.hidden&&topic.style.display!=='none','search finds current article');input.value='';input.dispatchEvent(new Event('input'));
      results.push({number,cards:hashes,copy:5,platforms:boxes.map(b=>b.dataset.platform),published:false});
    }
    return {status:'PASS',article_count:stories.length,results};
  }.toString()+')('+JSON.stringify(numbers)+')',awaitPromise:true,returnByValue:true});
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));
  fs.mkdirSync(path.dirname(output),{recursive:true});
  fs.writeFileSync(output,JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({articles:r.result.value.article_count,new_articles_checked:numbers.length,cards:numbers.length*6,copy_buttons:numbers.length*5,platforms:3,status:'PASS'}));
}finally{await page.close();}
