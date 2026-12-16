import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/viewer/?raw-labels='+Date.now()+'#experiment=R013&variant=1-raw');
try{
 const r=await page.call('Runtime.evaluate',{expression:'('+async function(){
   for(let i=0;i<120&&!window.spriteReviewApp;i++)await new Promise(r=>setTimeout(r,30));
   if(!window.spriteReviewApp)throw Error('viewer not ready');const rows=[];
   for(const variant of ['1-raw','2-raw']){
     await spriteReviewApp.update({variant});
     for(const c of document.querySelectorAll('#comparison .art-card')){
       const dimensions=c.querySelector('.asset-dims>span').textContent,ref=[...c.querySelectorAll('a')].find(a=>a.textContent==='這次提供的參照');
       if(!dimensions.endsWith(' 原圖')||dimensions.includes('原始參照')||!ref||(await fetch(ref.href)).status!==200)throw Error('wrong image role label');
       rows.push({variant,dimensions,badge:c.querySelector('.badge').textContent,reference:ref.getAttribute('href')});
     }
   }
   return {status:'PASS',rows};
 }.toString()+')()',awaitPromise:true,returnByValue:true});
 assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));assert.equal(r.result.value.rows.length,4);assert(r.result.value.rows.every(x=>x.badge.includes('作者尚未驗收')));
 fs.writeFileSync('sprite-pixel-lab/research/ui/REVIEW-20261216/checks/raw-label-readback.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});console.log('Four raw output labels/reference links PASS');
}finally{await page.close();}
