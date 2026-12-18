import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const folder='sprite-comfyui-lab/research/reviews/OWNER-20261218-01/browser';fs.mkdirSync(folder,{recursive:false});
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value}
const result={status:'PASS',new_image_calls:0,new_graphs:0};
const page=await openPage('http://127.0.0.1:8770/viewer/#round=R004&stage=heads');
try{
 await page.call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 result.viewer=await evaluate(page,async()=>{
  for(let i=0;i<100&&document.getElementById('owner-count').textContent!=='2';i++)await new Promise(r=>setTimeout(r,50));
  if(document.getElementById('owner-count').textContent!=='2')throw Error('Acceptance count missing');
  if(!document.getElementById('trial-status').textContent.includes('2/2已接受'))throw Error('Acceptance badge missing');
  const text=document.getElementById('owner-assessment').textContent;
  if(!['A較深','B較柔和','沒有選定勝組'].every(s=>text.includes(s)))throw Error('Feedback nuance missing');
  const images=[...document.querySelectorAll('#face-results img')];await Promise.all(images.map(x=>x.decode()));
  if(images.length!==3||images.some(im=>im.naturalWidth!==128||im.naturalHeight!==128))throw Error('Wrong common head windows');
  const notes=[...document.querySelectorAll('#face-results article p')].map(x=>x.textContent);
  if(!notes.slice(1).every(s=>s.includes('使用者接受：最終修臉合成')))throw Error('Final scope label missing');
  return {badge:document.getElementById('trial-status').textContent,accepted:2,style_observation:text,notes};
 });
 const shot=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(folder+'/viewer-accepted.png',Buffer.from(shot.data,'base64'),{flag:'wx'});
 await page.call('Runtime.evaluate',{expression:"document.getElementById('stage').value='raw';document.getElementById('stage').dispatchEvent(new Event('change'));"});
 result.native_scope=await evaluate(page,async()=>{
  for(let i=0;i<100&&!document.querySelector('#face-results article:nth-child(2) p')?.textContent.includes('本次驗收範圍是貼回後');i++)await new Promise(r=>setTimeout(r,50));
  const notes=[...document.querySelectorAll('#face-results article p')].slice(1).map(x=>x.textContent);if(notes.length!==2||notes.some(s=>!s.includes('本次驗收範圍是貼回後修臉效果')))throw Error('Raw acceptance incorrectly projected');return notes;
 });
 await page.call('Runtime.evaluate',{expression:"document.getElementById('round').value='R003';document.getElementById('round').dispatchEvent(new Event('change'));"});
 result.prior_rejection=await evaluate(page,async()=>{
  for(let i=0;i<100&&!document.getElementById('trial-status').textContent.includes('R003');i++)await new Promise(r=>setTimeout(r,50));
  const badge=document.getElementById('trial-status').textContent;if(!badge.includes('退回')||document.getElementById('owner-count').textContent!=='0')throw Error('Prior rejection overwritten');return badge;
 });
}finally{await page.close()}
const reader=await openPage('http://127.0.0.1:8770/devlogs/');
try{result.journal=await evaluate(reader,async()=>{
 for(let i=0;i<100&&!document.querySelector('.topic[data-number="2"]');i++)await new Promise(r=>setTimeout(r,50));
 const post=document.querySelector('.topic[data-number="2"]');if(!post)throw Error('U002 missing');post.open=true;
 const text=post.innerText;if(!text.includes('使用者已確認兩張修臉合成都可接受')||!text.includes('沒有選定勝組'))throw Error('Current copy missing feedback');
 if(post.querySelectorAll('input[data-platform]').length!==3||post.querySelectorAll('input[data-platform]:checked').length!==0)throw Error('Publication status drifted');
 const images=[...post.querySelectorAll('img')];images.forEach(x=>x.loading='eager');await Promise.all(images.map(x=>x.decode()));
 if(images.length!==6||images.some(im=>im.naturalWidth!==1080||im.naturalHeight!==1350))throw Error('Cards missing');
 return {cards:6,publication_checked:0,platform_count:3,copy_updated:true};
})}finally{await reader.close()}
fs.writeFileSync(folder+'/readback.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
