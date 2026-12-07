// Owned tabs only; metadata/projection checks after the observed animation run.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const run=process.argv[2]||'FINAL-METADATA-A01';if(!/^FINAL-METADATA-A[0-9]{2}$/.test(run))throw Error('Invalid append-only run');const out=new URL('./checks/'+run+'/',import.meta.url);if(fs.existsSync(out))throw Error('Preserve prior QA');fs.mkdirSync(out,{recursive:true});
const results=[];
for(const [name,url]of [['viewer','http://127.0.0.1:8767/viewer/?review=R008#version=ATLAS-V002&direction=SW&frame=F05&reference=baseline'],['workflow','http://127.0.0.1:8767/viewer/workflows.html']]){
 const {call,close}=await openPage(url);try{
  const expression=name==='viewer'?`(async()=>{for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));await Promise.all([document.querySelector('#raw').decode(),document.querySelector('#guide').decode()]);const note=document.querySelector('#metrics').textContent;return {left:document.querySelector('#guide').src,right:document.querySelector('#raw').src,note,unknownLine:note.split('\\n').find(s=>s.startsWith('仍未知：')),version:document.querySelector('#version').value,frame:document.querySelector('#frame').value,direction:document.querySelector('#direction').value};})()`:
  `(async()=>{await document.fonts.ready;return {svgs:document.querySelectorAll('svg.flowchart').length,cards:document.querySelectorAll('.method-card').length,first:document.querySelector('.method-card').id,actualLateQc:document.body.textContent.includes('頭QC晚於參照使用'),futureRule:document.body.textContent.includes('此圖是後續規則')};})()`;
  const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const v=r.result.value;
  if(name==='viewer'&&(!v.left.includes('/R006/exports/SW/')||!v.right.includes('/R008/exports/SW/')||v.version!=='ATLAS-V002'||v.frame!=='F05'||v.direction!=='SW'||!v.note.includes('作者尚未驗收')||/作者|接受|驗收/.test(v.unknownLine||'')))throw Error('Review state/quality UNKNOWN or same-frame mapping mismatch');
  if(name==='workflow'&&(v.svgs<6||v.cards!==23||v.first!=='method-POSE-METHOD-LINEAGE'||!v.actualLateQc||!v.futureRule))throw Error('Workflow diagram/history policy mismatch '+JSON.stringify(v));
  v.widths=[];for(const width of [1280,390]){await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});const m=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});if(m.result.value.document>width)throw Error('Overflow '+name+' '+width);v.widths.push(m.result.value);}
  results.push({name,...v});
 }finally{await close();}
}
fs.writeFileSync(new URL('receipt.json',out),JSON.stringify({status:'PASS',scope:'Same-frame source paths, owner-review versus quality-unknown separation, real SVG workflow/history diagrams and mobile layout; no art acceptance',results},null,2)+'\n');console.log(JSON.stringify({status:'PASS',pages:2}));
