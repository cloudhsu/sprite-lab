import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/devlogs/?repeat='+Date.now());
try{
  const result=await page.call('Runtime.evaluate',{expression:'('+async function(){
    const check=(v,m)=>{if(!v)throw Error(m);},s=stories.find(x=>x.post_id==='X007');
    check(s&&s.status==='draft','X007 draft');
    const topic=document.querySelector('.topic[data-number="7"]');topic.open=true;
    const boxes=[...topic.querySelectorAll('input[data-platform]')];
    check(boxes.length===3&&boxes.every(b=>!b.checked),'three unpublished platforms');
    const platforms=boxes.map(b=>b.dataset.platform);check(platforms.includes('facebook')&&platforms.includes('instagram')&&platforms.includes('threads'),'all platforms');
    const images=[...topic.querySelectorAll('img')],hashes=[];check(images.length===6,'six cards');
    for(const [i,im]of images.entries()){
      im.loading='eager';await im.decode();check(im.naturalWidth===1080&&im.naturalHeight===1350,'card dimensions');
      const res=await fetch(im.src,{cache:'no-store'}),sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await res.arrayBuffer()))].map(v=>v.toString(16).padStart(2,'0')).join('');
      check(sha===s.images[i].sha256,'actual current card hash');hashes.push(sha);
    }
    let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async value=>{copied=value;}},configurable:true});
    for(const [key,value]of [['fb',s.facebook],...s.threads.map((v,i)=>['thread-'+i,v]),['ig',s.instagram]]){
      copied='';topic.querySelector('[data-copy="7-'+key+'"]').click();for(let i=0;i<40&&!copied;i++)await new Promise(r=>setTimeout(r,10));check(copied===value,'exact copy '+key);
    }
    const input=document.getElementById('search');input.value='同提示詞';input.dispatchEvent(new Event('input'));check(!topic.hidden&&topic.style.display!=='none','search finds repeat article');
    const before=JSON.stringify(s);boxes[1].checked=true;boxes[1].dispatchEvent(new Event('change',{bubbles:true}));check(JSON.stringify(s)===before,'temporary checkbox leaves official source unchanged');
    return {status:'PASS',post:'X007',cards:hashes,exact_copy_buttons:5,platforms,all_formally_unpublished:true,checkbox_no_official_mutation:true,search:true};
  }.toString()+')()',awaitPromise:true,returnByValue:true});
  assert(!result.exceptionDetails,JSON.stringify(result.exceptionDetails));
  fs.writeFileSync('sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X007/LAYOUT-A02/browser.json',JSON.stringify(result.result.value,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({post:'X007',cards:6,copy:5,platforms:3,search:'PASS'}));
}finally{await page.close();}
