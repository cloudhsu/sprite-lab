// Scoped viewer readback via the existing owned-tab CDP helper; no art acceptance.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./browser-QA-A02.json',import.meta.url);
if(fs.existsSync(out))throw Error('Keep previous receipt');
const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?review=W-20261202#version=ATLAS-V002&direction=W&frame=F02&inspection=native');
try{
 const expression=`(async()=>{
  for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
  if(!window.poseViewer)throw Error('Viewer failed to initialize');
  const control=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  const rows=[];
  for(const version of ['ATLAS-V001','ATLAS-V002']){
   control('version',version);control('direction','W');control('inspection','native');
   for(const frame of ['F01','F02','F03','F04','F05','F07','F08']){
    control('frame',frame);await document.getElementById('raw').decode();
    const note=document.getElementById('metrics').textContent,raw=document.getElementById('raw');
    if(!note.includes('作者回饋（缺陷仍存在）')||!note.includes('F5的劍尖跑到F4')||!raw.src.includes('/R006/exports/W/raw-cells/'+frame+'.png'))throw Error('Feedback/source mismatch');
    if(frame==='F02'&&(!note.includes('364/364')||!note.includes('146/146')))throw Error('F02 part visibility missing');
    if(frame==='F04'&&!note.includes('F05跨格刀尖'))throw Error('Retained F04 foreign fragment missing');
    if(frame==='F05'&&!note.includes('170'))throw Error('Retained measured F05 grid failure missing');
    const unknown=note.split('\\n').find(t=>t.startsWith('仍未知：'));
    if(/作者|接受|驗收/.test(unknown||''))throw Error('Owner state mixed into quality unknowns');
    rows.push({version,frame,raw:raw.src,size:[raw.naturalWidth,raw.naturalHeight],note});
   }
  }
  control('inspection','selected');control('frame','F08');await document.getElementById('raw').decode();
  const s=poseViewer.versions.find(v=>v.id==='ATLAS-V002').directions.W;
  if(s.frames.find(f=>f.id==='F01').sha256!==s.frames.find(f=>f.id==='F08').sha256)throw Error('F08 mapping changed');
  control('direction','S');control('frame','F05');
  const unaffected=document.getElementById('metrics').textContent;
  if(unaffected.includes('W向的F1/7/8')||!unaffected.includes('作者尚未驗收'))throw Error('Owner W feedback leaked to another direction');
  control('direction','W');control('frame','F02');control('inspection','native');
  return {rows,unaffected,f08_reuses_f01:true};
 })()`;
 const response=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
 if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));
 const result=response.result.value;result.widths=[];
 for(const width of [1280,390]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});
  const m=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});
  if(m.result.value.document>width)throw Error('Horizontal overflow');result.widths.push(m.result.value);
 }
 fs.writeFileSync(out,JSON.stringify({status:'PASS',recorded_at_utc:new Date().toISOString(),scope:'Two existing versions, W owner/projection/AI separation, fixed raw paths, F08 reuse, S unaffected and responsive layout; not repair or art acceptance',...result},null,2)+'\n');
 console.log(JSON.stringify({status:'PASS',frame_views:result.rows.length,widths:result.widths}));
}finally{await close();}
