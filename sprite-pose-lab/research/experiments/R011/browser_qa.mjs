// Owned tabs; source/timing checks are not artistic acceptance.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const receipt=JSON.parse(fs.readFileSync(new URL('../../publications/POSE-R011-P006/build-receipt.json',import.meta.url),'utf8'));
const out=new URL('./checks/BROWSER-A01.json',import.meta.url);if(fs.existsSync(out))throw Error('Preserve prior QA');
const results=[];
for(const [name,url]of [
 ['viewer','http://127.0.0.1:8767/viewer/?review=R011#version=ATLAS-W-P011&direction=W&frame=F01&inspection=native&reference=baseline'],
 ['reader','http://127.0.0.1:8767/devlogs/'],['workflow','http://127.0.0.1:8767/viewer/workflows.html']]){
 const {call,close}=await openPage(url);
 try{
  let expression;
  if(name==='viewer')expression=`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));if(!window.poseViewer)throw Error('Viewer not initialized');
   const $=id=>document.getElementById(id),set=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'));};
   const cases=[['ATLAS-W-A010','/R010/exports/A/W/'],['ATLAS-W-B010','/R010/exports/B/W/'],['ATLAS-W-P011','/R011/exports/W/']],rows=[],animations=[];
   for(const [version,prefix]of cases){
    set('version',version);set('direction','W');set('inspection','selected');
    for(const frame of ['F01','F02','F03','F04','F05','F06','F07','F08']){
     set('frame',frame);await $('raw').decode();const note=$('metrics').textContent,unknown=note.split('\\n').find(x=>x.startsWith('仍未知：'));
     if(!$('raw').src.includes(prefix+'frames/'+frame+'.png')||!note.includes('作者尚未驗收')||/作者|驗收|接受/.test(unknown||''))throw Error('Source or owner/unknown mismatch');
     rows.push({version,frame,raw:$('raw').src,note,size:[$('raw').naturalWidth,$('raw').naturalHeight]});
    }
    $('loop').checked=false;await poseViewer.play();await new Promise(r=>setTimeout(r,950));
    const phases=[...new Set(poseViewer.trace.filter(t=>t.state!=='ENDED').map(t=>t.frame))];
    if(poseViewer.playing||$('frame').value!=='F08'||!$('play-state').textContent.includes('745ms')||phases.join(',')!=='F01,F02,F03,F04,F05,F06,F07,F08')throw Error('One-shot timing/phases');
    animations.push({version,trace:poseViewer.trace,end:$('play-state').textContent});
   }
   set('version','ATLAS-W-P011');set('reference-view','baseline');set('inspection','native');const comparisons=[];
   for(const frame of ['F01','F08']){
    set('frame',frame);await Promise.all([$('raw').decode(),$('guide').decode()]);
    if(!$('raw').src.includes('/R011/exports/W/raw-cells/'+frame+'.png')||!$('guide').src.includes('/R010/exports/A/W/raw-cells/'+frame+'.png'))throw Error('Native repair/history mismatch');
    if(!$('metrics').textContent.includes('錯誤消失')&&!$('metrics').textContent.includes('錯接錯誤消失'))throw Error('Repair scope note missing');
    comparisons.push({frame,left:$('guide').src,right:$('raw').src,note:$('metrics').textContent});
   }
   set('inspection','atlas');await $('raw').decode();if($('raw').naturalWidth!==1254||!$('raw').src.includes('/R011/attempts/'))throw Error('Whole raw missing');
   set('version','ATLAS-V002');set('direction','SW');set('frame','F05');set('inspection','selected');set('reference-view','baseline');await Promise.all([$('raw').decode(),$('guide').decode()]);
   const oldSW={left:$('guide').src,right:$('raw').src};if(!oldSW.left.includes('/R006/exports/SW/')||!oldSW.right.includes('/R008/exports/SW/'))throw Error('Original SW changed');
   set('version','ATLAS-W-P011');set('direction','W');set('frame','F01');set('inspection','native');set('reference-view','baseline');
   return {rows,animations,comparisons,oldSW};
  })()`;
  else if(name==='reader')expression=`(async()=>{
   await document.fonts.ready;const images=[...document.querySelectorAll('.gallery img')];for(const i of images)i.loading='eager';await Promise.all(images.map(i=>i.decode()));
   const search=document.getElementById('search');search.value='近側手這次空出來了';search.dispatchEvent(new Event('input'));const matched=[...document.querySelectorAll('.topic')].filter(t=>!t.hidden).length;search.value='';search.dispatchEvent(new Event('input'));
   window.__copied=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.__copied.push(t)},configurable:true});for(const b of document.querySelectorAll('[data-copy]')){b.click();await new Promise(r=>setTimeout(r,15));}
   const expected=stories.flatMap(s=>[s.facebook,...s.threads]),card=images.at(-4),bytes=await(await fetch(card.src,{cache:'no-store'})).arrayBuffer();
   const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
   return {topics:stories.length,drafts:stories.filter(s=>s.status==='draft').length,published:stories.filter(s=>s.status==='published').length,images:images.map(i=>[i.naturalWidth,i.naturalHeight]),matched,copyCount:__copied.length,copyBytesMatch:JSON.stringify(__copied)===JSON.stringify(expected),correctedCard3:{src:card.src,sha256:hash}};
  })()`;
  else expression=`({cards:document.querySelectorAll('.method-card').length,svgs:document.querySelectorAll('svg.flowchart').length,hasR010:!!document.getElementById('method-POSE-R010'),hasR011:!!document.getElementById('method-POSE-R011'),hasP006:!!document.getElementById('method-POSE-P006'),method011:document.body.textContent.includes('版本 0.11')})`;
  const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const value=r.result.value;
  if(name==='reader'&&(value.topics!==6||value.drafts!==6||value.published!==0||value.images.length!==36||value.images.some(s=>s[0]!==1080||s[1]!==1350)||value.matched!==1||value.copyCount!==24||!value.copyBytesMatch||value.correctedCard3.sha256!==receipt.cards[2].sha256))throw Error('Reader or updated card mismatch');
  if(name==='workflow'&&(value.cards!==29||value.svgs<9||!value.hasR010||!value.hasR011||!value.hasP006||!value.method011))throw Error('Workflow lineage missing');
  value.widths=[];for(const width of [1280,390]){
   await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});const m=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});if(m.result.value.document>width)throw Error('Overflow '+name);value.widths.push(m.result.value);
  }
  results.push({name,...value});
 }finally{await close();}
}
fs.writeFileSync(out,JSON.stringify({status:'PASS',recorded_at_utc:new Date().toISOString(),scope:'Three focused versions/24 frame views, native F1/F8 vs history, three 745ms once traces, old SW, six drafts/36PNG/24copy/search, actual corrected-card bytes, 29 workflow sources/9SVG and responsive layout; not animation art acceptance',results},null,2)+'\n');console.log(JSON.stringify({status:'PASS',pages:3,versions:3,frame_views:24}));
