import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./browser-qa-A02.json',import.meta.url);
if(fs.existsSync(out))throw Error('Retain prior QA receipt');
const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?review=expansion#version=ATLAS-W-P011&direction=W&frame=F01&inspection=native&reference=baseline');
try{
 const result=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
  for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
  if(!window.poseViewer)throw Error('Viewer not initialized');
  const $=id=>document.getElementById(id),set=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('change'));};
  if($('action').options.length!==8||document.querySelectorAll('#coverage-table button').length!==64)throw Error('Action/clip count');
  const text=$('coverage-table').textContent;
  if((text.match(/已有診斷版/g)||[]).length!==8||(text.match(/未製作/g)||[]).length!==56)throw Error('False coverage');
  await Promise.all([$('raw').decode(),$('guide').decode()]);
  if(!$('raw').src.includes('/R011/exports/W/raw-cells/F01.png')||!$('guide').src.includes('/R010/exports/A/W/raw-cells/F01.png'))throw Error('Old deep link or baseline changed');
  if(!$('metrics').textContent.includes('大致上看起來沒問題')||!$('metrics').textContent.includes('未逐格'))throw Error('Qualified feedback missing');
  const missing=[];
  for(const action of ['idle','move','dash','atk02','atk03','cast','hurt']){
   set('action',action);
   if(!$('raw').hidden||$('raw').hasAttribute('src')||!$('guide').hidden||$('guide').hasAttribute('src')||!$('play').disabled||!$('version').disabled||$('strip').children.length)throw Error('False artwork/playback '+action);
   if(!$('status').textContent.includes('尚未產製')||!$('metrics').textContent.includes('試案'))throw Error('Missing proposal boundary '+action);
   set('background','dark');await poseViewer.play();if(poseViewer.playing)throw Error('Empty action played');
   missing.push({action,status:$('status').textContent,disabled:$('play').disabled});
  }
  document.querySelector('#coverage-table button[data-action=atk01][data-direction=W]').click();
  set('inspection','native');set('reference-view','baseline');set('frame','F08');
  await Promise.all([$('raw').decode(),$('guide').decode()]);
  if($('action').value!=='atk01'||$('version').value!=='ATLAS-W-P011'||!$('raw').src.includes('/R011/exports/W/raw-cells/F08.png'))throw Error('Return from missing action failed');
  const native8={left:$('guide').src,right:$('raw').src};
  $('loop').checked=false;await poseViewer.play();await new Promise(r=>setTimeout(r,950));
  if(poseViewer.playing||$('frame').value!=='F08'||!$('play-state').textContent.includes('745ms'))throw Error('Existing playback regression');
  const phases=[...new Set(poseViewer.trace.filter(t=>t.state!=='ENDED').map(t=>t.frame))];if(phases.length!==8)throw Error('Phase playback');
  set('version','R001');set('arm','B');await $('raw').decode();if(!$('raw').src.includes('POSE-R001-SE-F05-B-A01'))throw Error('Original B regression');
  set('version','ATLAS-V002');set('direction','SW');set('inspection','selected');set('frame','F05');set('reference-view','baseline');
  await Promise.all([$('raw').decode(),$('guide').decode()]);if(!$('raw').src.includes('/R008/')||!$('guide').src.includes('/R006/'))throw Error('SW regression');
  // In-memory fixture only: one produced direction for a future action.
  const original=poseViewer.versions.find(v=>v.id==='ATLAS-W-P011');
  poseViewer.versions.push({...original,id:'TEST-ONLY-PARTIAL',action:'atk02',directions:{NW:original.directions.W}});
  const clip=poseViewer.production.clips.find(c=>c.action==='atk02'&&c.direction==='NW'),snapshot={...clip};
  clip.production_status='PLAYABLE_DIAGNOSTIC_WITH_LIMITATIONS';clip.selected_version='TEST-ONLY-PARTIAL';
  document.querySelector('#coverage-table button[data-action=atk02][data-direction=NW]').click();
  if($('version').value!=='TEST-ONLY-PARTIAL'||$('direction').value!=='NW')throw Error('Partial fixture produced direction');
  document.querySelector('#coverage-table button[data-action=atk02][data-direction=SE]').click();
  if($('direction').value!=='SE'||!$('raw').hidden||$('raw').hasAttribute('src')||!$('play').disabled||!$('status').textContent.includes('SE'))throw Error('Missing direction fell back to NW');
  const partialDirection={fixture:'in-memory existing artwork only; no file changes or new motion art',requested:'SE',displayed:$('direction').value,playDisabled:$('play').disabled};
  Object.assign(clip,snapshot);poseViewer.versions.pop();
  document.querySelector('#coverage-table button[data-action=atk01][data-direction=W]').click();
  set('version','ATLAS-W-P011');set('direction','W');set('frame','F01');
  return {actions:8,slots:64,existingDiagnostic:8,notProduced:56,missing,partialDirection,native8,playback:{duration_ms:745,phases},ownerFeedback:'Qualified overall feedback; no explicit per-cell acceptance'};
 })()`});
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));
 const proof=result.result.value;proof.widths=[];
 for(const width of [1280,390]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});
  const r=await call('Runtime.evaluate',{expression:"document.getElementById('coverage').open=true;({viewport:innerWidth,document:document.documentElement.scrollWidth})",returnByValue:true});
  if(r.result.value.document>width)throw Error('Horizontal document overflow');proof.widths.push(r.result.value);
 }
 fs.writeFileSync(out,JSON.stringify({status:'PASS_WEB_BEHAVIOR_NOT_ART_ACCEPTANCE',recorded_at_utc:new Date().toISOString(),...proof},null,2)+'\n');
 console.log(JSON.stringify({status:'PASS_WEB_BEHAVIOR_NOT_ART_ACCEPTANCE',actions:8,slots:64,notProduced:56,oldPlayback745:true}));
}finally{await close();}
