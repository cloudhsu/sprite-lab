// Owned-tab browser QA for the actual pose viewer and its independent reader.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';

const run=process.argv[2]||'BROWSER-A01';
if(!/^BROWSER-A\d{2}$/.test(run))throw Error('Use append-only BROWSER-A01 style run ID');
const folder=new URL('./checks/'+run+'/',import.meta.url);
if(fs.existsSync(folder))throw Error('Preserve previous browser run');
fs.mkdirSync(folder,{recursive:true});
const results=[];
for(const [name,url] of [['viewer','http://127.0.0.1:8767/viewer/'],['reader','http://127.0.0.1:8767/devlogs/']]){
 const {call,close}=await openPage(url);
 try{
  const expression=name==='viewer'?`(async()=>{for(let i=0;i<100&&!document.querySelector('#raw-link').href.includes('raw.png');i++)await new Promise(r=>setTimeout(r,50));await document.fonts.ready;const outcomes=[];for(const arm of ['A','B']){const control=document.querySelector('#arm');control.value=arm;control.dispatchEvent(new Event('change'));await Promise.all([...document.querySelectorAll('.scene img:not([hidden])')].map(i=>i.decode()));outcomes.push({arm,raw:document.querySelector('#raw').src,width:document.querySelector('#raw').naturalWidth,height:document.querySelector('#raw').naturalHeight,guide:document.querySelector('#guide').src});}document.querySelector('#background').value='dark';document.querySelector('#background').dispatchEvent(new Event('change'));document.querySelector('#bones').checked=true;document.querySelector('#bones').dispatchEvent(new Event('change'));await document.querySelector('#overlay').decode();return {heading:document.querySelector('h1').textContent,status:document.querySelector('#status').textContent,outcomes,overlayShown:!document.querySelector('#overlay').hidden,background:document.querySelector('#result-scene').className};})()`:
  `(async()=>{await document.fonts.ready;const images=[...document.querySelectorAll('.gallery img')];for(const i of images)i.loading='eager';await Promise.all(images.map(i=>i.decode()));const search=document.querySelector('#search');search.value='骨架';search.dispatchEvent(new Event('input'));const matched=[...document.querySelectorAll('.topic')].filter(t=>!t.hidden).length;search.value='__NO_SUCH_TOPIC__';search.dispatchEvent(new Event('input'));const missed=[...document.querySelectorAll('.topic')].filter(t=>!t.hidden).length;search.value='';search.dispatchEvent(new Event('input'));window.__copied=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.__copied.push(t)},configurable:true});for(const button of document.querySelectorAll('[data-copy]')){button.click();await new Promise(r=>setTimeout(r,15));}const expected=[stories[0].facebook,...stories[0].threads];return {heading:document.querySelector('h1').textContent,topics:stories.length,published:stories.filter(s=>s.status==='published').length,drafts:stories.filter(s=>s.status==='draft').length,images:images.map(i=>({width:i.naturalWidth,height:i.naturalHeight})),matched,missed,copyCount:window.__copied.length,copyBytesMatch:JSON.stringify(expected)===JSON.stringify(window.__copied),copyScope:'Actual buttons with stubbed clipboard sink; OS clipboard not altered'};})()`;
  const response=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));
  const value=response.result.value;
  if(value.heading!=='2D 精靈圖研究｜骨架引導整圖實驗')throw Error('Wrong series heading');
  if(name==='viewer'&&(!value.status.includes('作者尚未驗收')||!value.status.includes('未採用')||value.outcomes.some(x=>x.width!==1254||x.height!==1254)||!value.overlayShown||!value.background.includes('dark')))throw Error('Viewer state mismatch');
  if(name==='reader'&&(value.topics!==1||value.drafts!==1||value.published!==0||value.images.length!==6||value.images.some(i=>i.width!==1080||i.height!==1350)||value.matched!==1||value.missed!==0||value.copyCount!==4||!value.copyBytesMatch))throw Error('Reader content/copy mismatch');
  value.widths=[];
  for(const width of [1280,390]){
   await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
   const measure=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});
   if(measure.result.value.document>width)throw Error('Horizontal overflow '+name+' '+width);
   value.widths.push(measure.result.value);
  }
  results.push({name,url,...value});
 }finally{await close();}
}
const record={status:'PASS',scope:'Viewer states and diary images/search/copy/mobile; not live animation or art acceptance',recorded_at_utc:new Date().toISOString(),results};
fs.writeFileSync(new URL('receipt.json',folder),JSON.stringify(record,null,2)+'\n');
console.log(JSON.stringify({status:'PASS',pages:results.length,receipt:new URL('receipt.json',folder).pathname}));
