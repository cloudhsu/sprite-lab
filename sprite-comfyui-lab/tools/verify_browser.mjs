import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const root='sprite-comfyui-lab/research/initialization/COMFY-INIT-20261217/checks';
fs.mkdirSync(root,{recursive:true});
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;}
const result={};
const page=await openPage('http://127.0.0.1:8770/viewer/');
try{
 result.lab=await evaluate(page,async()=>{
  for(let i=0;i<100&&!document.getElementById('version').textContent;i++)await new Promise(r=>setTimeout(r,50));
  const version=document.getElementById('version').textContent;
  if(!version.includes('0.49.0')||!version.includes('81ede5430d11d1b4020e8bf0d84fbf990896696e'))throw Error('Wrong actual version');
  const urls=['/research/initialization/COMFY-INIT-20261217/environment.json','/devlogs/index.html','/METHOD.md','/EXPERIMENT_PLAN.md'];
  for(const u of urls)if(!(await fetch(u)).ok)throw Error('Missing formal link '+u);
  const blocked=[];for(const u of ['/runtime/ComfyUI/main.py','/%72untime/comfy-server.json','/%2e%2e/README.md']){const r=await fetch(u);if(![403,404].includes(r.status))throw Error('Private path served '+u);blocked.push({path:u,status:r.status});}
  return {version,environment:document.getElementById('environment').textContent,blocked};
 });
 await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
 result.mobile=await evaluate(page,()=>({viewport:innerWidth,content:document.documentElement.scrollWidth}));
 assert(result.mobile.content<=result.mobile.viewport+1);
}finally{await page.close();}
const comfy=await openPage('http://127.0.0.1:8188');
try{
 result.comfy=await evaluate(comfy,async()=>{
  for(let i=0;i<200&&(!document.getElementById('vue-app')?.childElementCount||!document.getElementById('graph-canvas'));i++)await new Promise(r=>setTimeout(r,100));
  const queue=await(await fetch('/queue')).json(),history=await(await fetch('/history')).json();
  if(queue.queue_running.length||queue.queue_pending.length||Object.keys(history).length)throw Error('Unexpected executed/queued graph');
  return {title:document.title,app_children:document.getElementById('vue-app')?.childElementCount||0,graph_canvas:!!document.getElementById('graph-canvas'),queue_running:0,queue_pending:0,history_entries:0,
   workflow_resource_warnings:document.body.innerText.includes('警告')||document.body.innerText.toLowerCase().includes('warning')};
 });
 assert(result.comfy.title.toLowerCase().includes('comfy'));assert(result.comfy.app_children>0);assert(result.comfy.graph_canvas);
}finally{await comfy.close();}
fs.writeFileSync(root+'/browser.json',JSON.stringify({status:'PASS',...result},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'PASS',...result}));
