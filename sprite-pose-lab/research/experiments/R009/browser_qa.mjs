// Reuse owned-tab CDP; actual sources, controls and timing, not artistic acceptance.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const output=new URL('./checks/BROWSER-A01.json',import.meta.url);
if(fs.existsSync(output))throw Error('Preserve earlier QA');
const results=[];
for(const [name,url]of [
 ['viewer','http://127.0.0.1:8767/viewer/?review=R009#version=ATLAS-W-B009&direction=W&frame=F02&reference=baseline'],
 ['reader','http://127.0.0.1:8767/devlogs/'],
 ['workflow','http://127.0.0.1:8767/viewer/workflows.html']]){
 const {call,close}=await openPage(url);
 try{
  let expression;
  if(name==='viewer')expression=`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
   if(!window.poseViewer)throw Error('No viewer');
   const $=id=>document.getElementById(id),set=(id,value)=>{$(id).value=value;$(id).dispatchEvent(new Event('change'));};
   const rows=[],animations=[];
   for(const arm of ['A','B']){
    set('version','ATLAS-W-'+arm+'009');set('direction','W');set('inspection','selected');
    for(const frame of ['F01','F02','F03','F04','F05','F06','F07','F08']){
     set('frame',frame);await $('raw').decode();
     if(!$('raw').src.includes('/R009/exports/'+arm+'/W/frames/'+frame+'.png'))throw Error('Cross-arm raw source');
     const note=$('metrics').textContent,unknown=note.split('\\n').find(s=>s.startsWith('仍未知：'));
     if(!note.includes('作者尚未驗收')||/作者|接受|驗收/.test(unknown||''))throw Error('Owner status mixed into unknown');
     rows.push({arm,frame,raw:$('raw').src,size:[$('raw').naturalWidth,$('raw').naturalHeight],note});
    }
    $('loop').checked=false;await poseViewer.play();await new Promise(r=>setTimeout(r,950));
    const phases=[...new Set(poseViewer.trace.filter(t=>t.state!=='ENDED').map(t=>t.frame))];
    if(poseViewer.playing||$('frame').value!=='F08'||!$('play-state').textContent.includes('745ms')||phases.join(',')!=='F01,F02,F03,F04,F05,F06,F07,F08')throw Error('One-shot phases/timing');
    animations.push({arm,phases,trace:poseViewer.trace,end:$('play-state').textContent});
   }
   set('version','ATLAS-W-B009');set('frame','F02');set('reference-view','baseline');await Promise.all([$('raw').decode(),$('guide').decode()]);
   const comparison={left:$('guide').src,right:$('raw').src,label:$('guide-label').textContent};
   if(!comparison.left.includes('/R009/exports/A/W/frames/F02.png')||!comparison.right.includes('/R009/exports/B/W/frames/F02.png'))throw Error('A/B same-frame comparison');
   set('inspection','native');set('frame','F08');await Promise.all([$('raw').decode(),$('guide').decode()]);
   if(!$('raw').src.includes('/B/W/raw-cells/F08.png')||!$('guide').src.includes('/A/W/raw-cells/F08.png'))throw Error('Native F08 confused with selected');
   set('inspection','atlas');await Promise.all([$('raw').decode(),$('guide').decode()]);
   if($('raw').naturalWidth!==1254||!$('raw').src.includes('ATLAS-B-A01/raw.png')||!$('guide').src.includes('ATLAS-A-A01/raw.png'))throw Error('Whole atlas source');
   set('version','ATLAS-V002');set('direction','SW');set('frame','F05');set('inspection','selected');set('reference-view','baseline');await Promise.all([$('raw').decode(),$('guide').decode()]);
   const originalSW={left:$('guide').src,right:$('raw').src};
   if(!originalSW.left.includes('/R006/exports/SW/')||!originalSW.right.includes('/R008/exports/SW/'))throw Error('Original SW comparison changed');
   set('version','ATLAS-W-B009');set('direction','W');set('frame','F02');set('reference-view','baseline');
   return {rows,animations,comparison,originalSW};
  })()`;
  else if(name==='reader')expression=`(async()=>{
   await document.fonts.ready;const images=[...document.querySelectorAll('.gallery img')];for(const i of images)i.loading='eager';await Promise.all(images.map(i=>i.decode()));
   const search=document.querySelector('#search');search.value='拿掉隱藏線';search.dispatchEvent(new Event('input'));const matched=[...document.querySelectorAll('.topic')].filter(t=>!t.hidden).length;
   search.value='';search.dispatchEvent(new Event('input'));window.__copied=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.__copied.push(t)},configurable:true});
   for(const b of document.querySelectorAll('[data-copy]')){b.click();await new Promise(r=>setTimeout(r,15));}
   const expected=stories.flatMap(s=>[s.facebook,...s.threads]);return {topics:stories.length,drafts:stories.filter(s=>s.status==='draft').length,published:stories.filter(s=>s.status==='published').length,images:images.map(i=>[i.naturalWidth,i.naturalHeight]),matched,copyCount:__copied.length,copyBytesMatch:JSON.stringify(__copied)===JSON.stringify(expected)};
  })()`;
  else expression=`({svgs:document.querySelectorAll('svg.flowchart').length,cards:document.querySelectorAll('.method-card').length,hasR009:!!document.getElementById('method-POSE-R009'),method09:document.body.textContent.includes('版本 0.9')})`;
  const response=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));const result=response.result.value;
  if(name==='reader'&&(result.topics!==5||result.drafts!==5||result.published!==0||result.images.length!==30||result.images.some(s=>s[0]!==1080||s[1]!==1350)||result.matched!==1||result.copyCount!==20||!result.copyBytesMatch))throw Error('Reader search/images/copy/publication mismatch');
  if(name==='workflow'&&(!result.hasR009||!result.method09||result.svgs<7))throw Error('Workflow update missing');
  result.widths=[];
  for(const width of [1280,390]){
   await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});
   const r=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});
   if(r.result.value.document>width)throw Error('Horizontal overflow '+name);result.widths.push(r.result.value);
  }
  results.push({name,...result});
 }finally{await close();}
}
fs.writeFileSync(output,JSON.stringify({status:'PASS',recorded_at_utc:new Date().toISOString(),scope:'Actual A/B frame sources, 745ms once playback, native/full-atlas, old SW comparison, five drafts/30 images/search/copy, workflow and responsive layout; no artistic acceptance',results},null,2)+'\n');
console.log(JSON.stringify({status:'PASS',pages:results.length,versions:2,frame_views:16}));
