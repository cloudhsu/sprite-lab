// Owned QA tab only. Playback trace is observed browser timing, not art acceptance.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const id=process.argv[2];if(!/^[A-Z0-9-]+$/.test(id||''))throw Error('Append-only run id required');
const out=new URL('./checks/'+id+'/',import.meta.url);if(fs.existsSync(out))throw Error('Retain earlier run');fs.mkdirSync(out,{recursive:true});
const target=process.argv[3]||'R002';if(!/^[A-Z0-9-]+$/.test(target))throw Error('Invalid version');
const results=[];
for(const [name,url] of [['viewer','http://127.0.0.1:8767/viewer/#version='+target+'&direction=SE&frame=F05'],['reader','http://127.0.0.1:8767/devlogs/']]){
 const {call,close}=await openPage(url);
 try{
  await call('Page.bringToFront');
  const expression=name==='viewer'?`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
   if(!window.poseViewer)throw Error('Viewer failed to initialize');
   const frames=[...document.querySelector('#frame').options].map(x=>x.value),seq=poseViewer.versions.find(v=>v.id==='${target}').directions.SE;
   const raw=document.querySelector('#raw');await raw.decode();const initial={frame:document.querySelector('#frame').value,raw:raw.src,size:[raw.naturalWidth,raw.naturalHeight],playDisabled:document.querySelector('#play').disabled};
   const complete=seq.frames.every(f=>f.raw),playback={complete};
   if(complete){await poseViewer.play();await new Promise(r=>setTimeout(r,900));Object.assign(playback,{trace:poseViewer.trace,playing:poseViewer.playing,finalFrame:document.querySelector('#frame').value,state:document.querySelector('#play-state').textContent});}
   const directionRuns=[];if(complete){for(const direction of Object.keys(poseViewer.versions.find(v=>v.id==='${target}').directions)){document.querySelector('#direction').value=direction;document.querySelector('#direction').dispatchEvent(new Event('change'));await poseViewer.play();await new Promise(r=>setTimeout(r,900));directionRuns.push({direction,finalFrame:document.querySelector('#frame').value,playing:poseViewer.playing,phases:[...new Set(poseViewer.trace.filter(t=>t.state!=='ENDED').map(t=>t.frame))]});}}
   const inspectionRuns=[];if(complete){document.querySelector('#direction').value='SE';document.querySelector('#direction').dispatchEvent(new Event('change'));document.querySelector('#frame').value='F08';document.querySelector('#frame').dispatchEvent(new Event('change'));for(const mode of ['native','atlas','selected']){document.querySelector('#inspection').value=mode;document.querySelector('#inspection').dispatchEvent(new Event('change'));await raw.decode();inspectionRuns.push({mode,url:raw.src,size:[raw.naturalWidth,raw.naturalHeight],groundVisible:!document.querySelector('#ground-svg').hidden});}}
   document.querySelector('#version').value='R001';document.querySelector('#version').dispatchEvent(new Event('change'));
   const arms=[];for(const arm of ['A','B']){document.querySelector('#arm').value=arm;document.querySelector('#arm').dispatchEvent(new Event('change'));await raw.decode();arms.push({arm,raw:raw.src,size:[raw.naturalWidth,raw.naturalHeight],note:document.querySelector('#metrics').textContent});}
   document.querySelector('#background').value='dark';document.querySelector('#background').dispatchEvent(new Event('change'));document.querySelector('#bones').checked=true;document.querySelector('#bones').dispatchEvent(new Event('change'));await document.querySelector('#overlay').decode();
   return {heading:document.querySelector('h1').textContent,status:document.querySelector('#status').textContent,initial,frames,available:seq.frames.filter(f=>f.raw).length,timings:seq.frames.map(f=>f.duration_ms),playback,directionRuns,inspectionRuns,arms,groundVisible:!document.querySelector('#ground-svg').hidden,overlayVisible:!document.querySelector('#overlay').hidden};})()`:
   `(async()=>{await document.fonts.ready;const images=[...document.querySelectorAll('.gallery img')];for(const i of images)i.loading='eager';await Promise.all(images.map(i=>i.decode()));const search=document.querySelector('#search');search.value='骨架';search.dispatchEvent(new Event('input'));const matched=[...document.querySelectorAll('.topic')].filter(x=>!x.hidden).length;search.value='__NO_SUCH_TOPIC__';search.dispatchEvent(new Event('input'));const missed=[...document.querySelectorAll('.topic')].filter(x=>!x.hidden).length;search.value='';search.dispatchEvent(new Event('input'));window.__copied=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.__copied.push(t)},configurable:true});for(const b of document.querySelectorAll('[data-copy]')){b.click();await new Promise(r=>setTimeout(r,15));}const expected=stories.flatMap(s=>[s.facebook,...s.threads]);return {heading:document.querySelector('h1').textContent,topics:stories.length,drafts:stories.filter(s=>s.status==='draft').length,published:stories.filter(s=>s.status==='published').length,images:images.map(i=>[i.naturalWidth,i.naturalHeight]),matched,missed,copyCount:__copied.length,copyBytesMatch:JSON.stringify(__copied)===JSON.stringify(expected)};})()`;
  const response=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));
  const v=response.result.value;if(v.heading!=='2D 精靈圖研究｜骨架引導整圖實驗')throw Error('Wrong theme');
  if(name==='viewer'){
   if(v.frames.length!==8||v.arms.some(a=>a.size[0]!==1254||!a.note.includes('作者確認'))||!v.groundVisible||!v.overlayVisible)throw Error('Viewer controls/content mismatch');
   if(v.timings.join(',')!=='90,90,140,65,65,95,110,90')throw Error('Wrong exposure timing');
   if(v.playback.complete){if(v.playback.playing||v.playback.finalFrame!=='F08'||!v.playback.state.includes('745ms'))throw Error('One-shot endpoint mismatch');const seen=[...new Set(v.playback.trace.filter(t=>t.state!=='ENDED').map(t=>t.frame))];if(seen.join(',')!=='F01,F02,F03,F04,F05,F06,F07,F08')throw Error('Live playback skipped a phase: '+seen);}
   else if(!v.initial.playDisabled)throw Error('Incomplete action offered playback');
   if(v.playback.complete&&(v.directionRuns.some(d=>d.finalFrame!=='F08'||d.playing||d.phases.join(',')!=='F01,F02,F03,F04,F05,F06,F07,F08')||v.inspectionRuns.length!==3||v.inspectionRuns[0].url===v.inspectionRuns[2].url||v.inspectionRuns[1].size[0]!==1254||v.inspectionRuns[1].groundVisible))throw Error('Direction playback or original-cell inspection mismatch');
  }else if(v.images.length!==v.topics*6||v.images.some(s=>s[0]!==1080||s[1]!==1350)||v.matched!==v.topics||v.missed||!v.copyBytesMatch||v.copyCount!==v.topics*4)throw Error('Reader/copy/image mismatch');
  v.widths=[];for(const width of [1280,390]){await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});const m=await call('Runtime.evaluate',{expression:'({viewport:innerWidth,document:document.documentElement.scrollWidth})',returnByValue:true});if(m.result.value.document>width)throw Error('Horizontal overflow '+name+' '+width);v.widths.push(m.result.value);}
  results.push({name,...v});
 }finally{await close();}
}
fs.writeFileSync(new URL('receipt.json',out),JSON.stringify({status:'PASS',scope:'Actual viewer controls, owner projections, completeness gate, optional live one-shot, reader images/search/copy; no art acceptance',recorded_at_utc:new Date().toISOString(),results},null,2)+'\n');
console.log(JSON.stringify({status:'PASS',pages:results.length,run:id}));
