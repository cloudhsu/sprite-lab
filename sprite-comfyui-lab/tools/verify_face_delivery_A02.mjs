import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const folder='sprite-comfyui-lab/research/experiments/R004/checks/BROWSER-A02';fs.mkdirSync(folder,{recursive:false});
const result={status:'PASS',stages:[]};
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;}
const page=await openPage('http://127.0.0.1:8770/viewer/#round=R004&stage=heads');
try{
 await page.call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 for(const stage of ['heads','raw','mapped','mask','final']){
  await page.call('Runtime.evaluate',{expression:`document.getElementById('stage').value=${JSON.stringify(stage)};document.getElementById('face-results').replaceChildren();document.getElementById('stage').dispatchEvent(new Event('change'));`});
  result.stages.push(await evaluate(page,async()=>{
   for(let i=0;i<120&&document.querySelectorAll('#face-results img').length!==3;i++)await new Promise(r=>setTimeout(r,50));
   const images=[...document.querySelectorAll('#face-results img')];if(images.length!==3)throw Error('Three panels missing');
   await Promise.all(images.map(im=>im.decode()));
   const stage=document.getElementById('stage').value;
   if(document.getElementById('graph-count').textContent!=='10'||document.getElementById('raw-count').textContent!=='2'||document.getElementById('owner-count').textContent!=='0')throw Error('Incorrect counts');
   if(!document.getElementById('trial-status').textContent.includes('作者尚未驗收'))throw Error('Missing owner status');
   const links=[...document.querySelectorAll('#face-results a')].map(a=>a.href);for(const url of links)if(!(await fetch(url)).ok)throw Error('Missing artifact '+url);
   const sizes=images.map(im=>[im.naturalWidth,im.naturalHeight]);if(['heads','mapped'].includes(stage)&&sizes.some(s=>s[0]!==128||s[1]!==128))throw Error('Unequal head window');
   if(['final','mask'].includes(stage)&&sizes.some(s=>s[0]!==512||s[1]!==512))throw Error('Canvas mismatch');
   return {stage,labels:[...document.querySelectorAll('#face-results h3')].map(x=>x.textContent),sizes,links};
  }));
 }
 await page.call('Runtime.evaluate',{expression:"document.getElementById('stage').value='heads';document.getElementById('stage').dispatchEvent(new Event('change'));"});
 await evaluate(page,async()=>{await new Promise(r=>setTimeout(r,250));await Promise.all([...document.querySelectorAll('#face-results img')].map(im=>im.decode()))});
 const shot=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(folder+'/viewer-desktop.png',Buffer.from(shot.data,'base64'),{flag:'wx'});
 await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
 result.mobile=await evaluate(page,()=>({width:innerWidth,content:document.documentElement.scrollWidth,panels:[...document.querySelectorAll('#face-results article')].map(x=>({label:x.querySelector('h3').textContent,y:x.getBoundingClientRect().top}))}));assert(result.mobile.content<=result.mobile.width+1);
 await page.call('Runtime.evaluate',{expression:"document.getElementById('round').value='R003';document.getElementById('round').dispatchEvent(new Event('change'));"});
 result.legacy=await evaluate(page,async()=>{for(let i=0;i<100&&document.getElementById('graph-count').textContent!=='2';i++)await new Promise(r=>setTimeout(r,50));if(document.getElementById('graph-count').textContent!=='2'||!document.getElementById('trial-status').textContent.includes('退回'))throw Error('Historical rejection lost');return document.getElementById('trial-status').textContent});
}finally{await page.close()}
const reader=await openPage('http://127.0.0.1:8770/devlogs/');
try{result.devlog=await evaluate(reader,async()=>{
 for(let i=0;i<100&&!document.querySelector('.topic[data-number="2"]');i++)await new Promise(r=>setTimeout(r,50));
 const post=document.querySelector('.topic[data-number="2"]');if(!post)throw Error('U002 missing');post.open=true;
 const images=[...post.querySelectorAll('img')];images.forEach(im=>im.loading='eager');await Promise.all(images.map(im=>im.decode()));
 if(images.length!==6||images.some(im=>im.naturalWidth!==1080||im.naturalHeight!==1350))throw Error('Six cards missing');
 if(post.querySelectorAll('input[data-platform]').length!==3||post.querySelectorAll('input[data-platform]:checked').length!==0)throw Error('Platform draft checkboxes incorrect');
 if(post.querySelectorAll('button[data-copy]').length!==5)throw Error('FB/3Threads/IG copy controls missing');
 const input=document.getElementById('search');input.value='白色不一定';input.dispatchEvent(new Event('input'));if(post.hidden)throw Error('Search missing new topic');
 return {cards:images.length,platforms:[...post.querySelectorAll('input[data-platform]')].map(x=>x.dataset.platform),copy_buttons:post.querySelectorAll('button[data-copy]').length,search:'PASS'};
})}finally{await reader.close()}
fs.writeFileSync(folder+'/browser-delivery.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
