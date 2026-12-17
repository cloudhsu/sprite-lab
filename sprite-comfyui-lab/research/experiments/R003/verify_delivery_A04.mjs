import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-comfyui-lab/research/experiments/R003/checks/BROWSER-A04';fs.mkdirSync(base,{recursive:false});
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;}
const result={status:'PASS'};
const page=await openPage('http://127.0.0.1:8770/viewer/');
try{
 result.viewer=await evaluate(page,async()=>{
  for(let i=0;i<100&&document.querySelectorAll('#trial-results img').length!==2;i++)await new Promise(r=>setTimeout(r,50));
  await Promise.all([...document.querySelectorAll('#trial-results img')].map(im=>im.decode()));
  const body=document.body.innerText;
  if(document.getElementById('graph-count').textContent!=='2'||document.getElementById('raw-count').textContent!=='2')throw Error('Wrong graph/raw counts');
  if(!body.includes('RAM逐次峰值未量得')||body.includes('0.02GiB'))throw Error('RAM correction missing');
  const images=[...document.querySelectorAll('#trial-results img')].map(im=>({url:im.getAttribute('src'),natural:[im.naturalWidth,im.naturalHeight],display_width:im.clientWidth}));
  if(images.some(im=>im.natural.join('x')!=='512x512'))throw Error('Wrong raw dimensions');
  const links=[...document.querySelectorAll('#trial-results a')].map(a=>a.href);
  for(const u of links)if(!(await fetch(u)).ok)throw Error('Missing artifact '+u);
  return {badge:document.getElementById('trial-status').textContent,images,links,owner_not_reviewed:body.includes('作者尚未驗收')};
 });
 const shot=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(base+'/viewer-desktop.png',Buffer.from(shot.data,'base64'),{flag:'wx'});
 await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
 result.mobile=await evaluate(page,()=>({width:innerWidth,content:document.documentElement.scrollWidth}));assert(result.mobile.content<=result.mobile.width+1);
}finally{await page.close();}
const reader=await openPage('http://127.0.0.1:8770/devlogs/');
try{
 result.devlog=await evaluate(reader,async()=>{
  for(let i=0;i<100&&document.querySelectorAll('img').length<6;i++)await new Promise(r=>setTimeout(r,50));
  const body=document.body.innerText;
  for(const s of ['ComfyUI','Facebook','Instagram','Threads','小模型在筆電上跑起來'])if(!body.includes(s))throw Error('Missing reader text '+s);
  const images=[...document.querySelectorAll('img')];images.forEach(im=>im.loading='eager');await Promise.all(images.map(im=>im.decode()));
  if(images.length!==6)throw Error('Expected six cards');
  if(!images.every(im=>im.naturalWidth===1080&&im.naturalHeight===1350))throw Error('Wrong card sizes');
  return {images:images.length,platforms:['Facebook','Instagram','Threads'],owner_not_reviewed:body.includes('作者尚未驗收'),buttons:[...document.querySelectorAll('button')].map(x=>x.textContent)};
 });
}finally{await reader.close();}
fs.writeFileSync(base+'/browser-delivery.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
