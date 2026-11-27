import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {openPage} from '../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';

const root=process.cwd(),registry=JSON.parse(fs.readFileSync('lab-registry.json','utf8')),results=[];
for(const lab of registry.labs){
 const {call,close}=await openPage(pathToFileURL(path.join(root,lab.devlog_web)).href);
 try{
  const r=await call('Runtime.evaluate',{expression:`(async()=>{await document.fonts.ready;const h=document.querySelector('h1')?.textContent;if(h!==${JSON.stringify(lab.theme)})throw Error('Wrong series heading '+h);return {heading:h,title:document.title};})()`,awaitPromise:true,returnByValue:true});
  if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));results.push({lab:lab.id,...r.result.value});
 }finally{await close();}
}
const layer=registry.labs.find(l=>l.id==='layer'),batch=path.join(root,layer.legacy_batch),{call,close}=await openPage(pathToFileURL(path.join(batch,'index.html')).href);
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 const checked=await evaluate(`(async()=>{const assert=(x,m)=>{if(!x)throw Error(m)};const topics=[...document.querySelectorAll('.topic')];assert(topics.length===22,'22 topics');assert(document.querySelector('h1').textContent===${JSON.stringify(layer.theme)},'series heading');const first=topics[0];await Promise.all([...first.querySelectorAll('img')].map(i=>i.decode()));let copied=null;Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{copied=text;}},configurable:true});document.querySelector('[data-copy="1-fb"]').click();await new Promise(r=>setTimeout(r,50));assert(copied.startsWith('【'+${JSON.stringify(layer.theme)}+'】'),'FB copy heading');document.querySelector('[data-copy="1-thread-0"]').click();await new Promise(r=>setTimeout(r,50));assert(copied.startsWith('1/3 【'+${JSON.stringify(layer.theme)}+'】'),'Threads copy heading');return {topics:topics.length,copyTheme:true,publishedLabels:topics.filter(t=>t.querySelector('.status').textContent.includes('已發布')).length};})()`);
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1000,deviceScaleFactor:1,mobile:false});
 const screenshot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync('docs/migrations/MLAB-001/preview-desktop.png',Buffer.from(screenshot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 const mobile=await evaluate(`({width:innerWidth,scroll:document.documentElement.scrollWidth})`);if(mobile.scroll>mobile.width+1)throw Error('Mobile horizontal overflow');
 results.push({lab:'layer-batch',...checked,mobile});
}finally{await close();}
fs.writeFileSync('docs/migrations/MLAB-001/browser-check.json',JSON.stringify({status:'PASS',scope:'Independent series pages, actual offline copy buttons, desktop/mobile; no real clipboard writes',results},null,2)+'\n');
console.log(JSON.stringify({status:'PASS',results}));
