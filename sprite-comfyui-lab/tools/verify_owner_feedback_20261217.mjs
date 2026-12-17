import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const folder='sprite-comfyui-lab/research/reviews/OWNER-20261217-01/checks';fs.mkdirSync(folder,{recursive:false});
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;}
const result={status:'PASS',additional_image_calls:0};
const page=await openPage('http://127.0.0.1:8770/viewer/?owner=COMFY-OWNER-20261217-01');
try{
 result.viewer=await evaluate(page,async()=>{
  for(let i=0;i<100&&document.querySelectorAll('.art-verdict').length!==2;i++)await new Promise(r=>setTimeout(r,50));
  const verdicts=[...document.querySelectorAll('.art-verdict')].map(x=>x.textContent);
  if(verdicts.length!==2||!verdicts.every(x=>x==='使用者不採用：臉部歪斜'))throw Error('Wrong owner verdicts');
  const counts=['graph-count','raw-count','owner-count'].map(id=>document.getElementById(id).textContent);
  if(counts.join('/')!=='2/2/0')throw Error('Wrong independent counts');
  const decision=await(await fetch('../research/reviews/OWNER-20261217-01/decision.json',{cache:'no-store'})).json();
  const images=[...document.querySelectorAll('#trial-results img')];await Promise.all(images.map(x=>x.decode()));
  const imageChecks=[];
  for(let i=0;i<images.length;i++){
   const bytes=await(await fetch(images[i].src,{cache:'no-store'})).arrayBuffer();
   const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
   if(digest!==decision.rejected[i].sha256)throw Error('Displayed raw not the reviewed asset');
   imageChecks.push({natural:[images[i].naturalWidth,images[i].naturalHeight],sha256:digest});
  }
  return {badge:document.getElementById('trial-status').textContent,verdicts,counts,imageChecks};
 });
 const screenshot=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(folder+'/viewer.png',Buffer.from(screenshot.data,'base64'),{flag:'wx'});
 await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
 result.mobile=await evaluate(page,()=>({width:innerWidth,content:document.documentElement.scrollWidth}));assert(result.mobile.content<=result.mobile.width+1);
}finally{await page.close();}
const reader=await openPage('http://127.0.0.1:8770/devlogs/?owner=COMFY-OWNER-20261217-01');
try{
 result.journal=await evaluate(reader,async()=>{
  const meta=await(await fetch('../research/publications/COMFYUI-SERIES/posts/U001/post.json',{cache:'no-store'})).json();
  if(meta.art_owner_review.status!=='REJECTED'||meta.owner_review.status!=='NOT_REVIEWED'||meta.published_platforms.length)throw Error('Art/article/publication scope mixed');
  const buttons=[...document.querySelectorAll('button')],expectations=[['複製FB文案',meta.facebook],['複製主文',meta.threads[0]],['複製回覆1',meta.threads[1]],['複製回覆2',meta.threads[2]],['複製IG文案',meta.instagram]];
  let captured=null;Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{captured=text;}},configurable:true});
  for(const [label,text] of expectations){const button=buttons.find(b=>b.textContent===label);if(!button)throw Error('Missing copy button '+label);captured=null;button.click();await new Promise(r=>setTimeout(r,10));if(captured!==text)throw Error('Copied wrong text '+label);}
  const images=[...document.querySelectorAll('img')];images.forEach(im=>im.loading='eager');await Promise.all(images.map(im=>im.decode()));
  if(images.length!==6||!images.every(im=>im.naturalWidth===1080&&im.naturalHeight===1350))throw Error('Wrong journal images');
  const boxes=[...document.querySelectorAll('input[type=checkbox]')];if(boxes.length!==3||boxes.some(x=>x.checked))throw Error('Publication changed');
  return {art_status:meta.art_owner_review.status,article_status:meta.owner_review.status,copied_texts_verified:5,
          'copy_scope':'Captured clipboard requests in this owned test tab; not an OS clipboard write.',images:images.length,publication_checkboxes:3,published_platforms:[]};
 });
}finally{await reader.close();}
fs.writeFileSync(folder+'/browser.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
