import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R039';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const before=read(base+'/checks/catalog-before-R039.json'),now=read('sprite-layer-lab/viewer/catalog.json');
assert.deepEqual({...now,versions:now.versions.filter(v=>!v.id.startsWith('R039-'))},before);
const expected=['CONTROL','CANDIDATE'].map(group=>({id:'R039-'+group,group,frames:read(base+'/sequences/'+group+'.json').frames}));
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R039-'+Date.now()+'#version=R039-CONTROL&direction=SE&frame=0&inspection=final');
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(expected){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms));
  const choose=(id,value)=>{const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&state.version!=='R039-CONTROL';i++)await pause(40);check(state.version==='R039-CONTROL','deeplink');
  const traces=[],captures=[];let active=null;const originalSelect=selectFrame,originalStop=stop;
  const capture=async(entry,id,index,selectedAt)=>{
   const image=document.getElementById('animated-image'),url=image.src;
   await image.decode();
   if(image.src!==url){entry.capture_errors.push('source changed before decode');return;}
   const canvas=document.createElement('canvas');canvas.width=canvas.height=512;const c=canvas.getContext('2d');c.imageSmoothingEnabled=false;c.drawImage(image,0,0,512,512);
   captures.push({id,index,phase:frames()[index].id,selectedAt,decodedAt:performance.now()-entry.start,source:url,data:canvas.toDataURL('image/png').split(',')[1]});
  };
  selectFrame=function(...args){originalSelect(...args);if(active){const entry=active;entry.transitions.push({index:state.frame,phase:frames()[state.frame].id,at:performance.now()-entry.start,source:document.getElementById('animated-image').src});if(entry.capture)entry.pending.push(capture(entry,entry.id,state.frame,entry.transitions.at(-1).at));}};
  stop=function(){if(active&&state.playing)active.stoppedAt=performance.now()-active.start;originalStop();};
  for(const row of expected){
   choose('version',row.id);document.querySelector('[data-direction="SE"]').click();choose('inspection','final');choose('speed','1');
   document.getElementById('composite-opaque').click();
   check(frames().length===3&&currentDirection().playback_mode==='once','explicitonce');
   check(frames().map(f=>f.duration_ms).join(',')==='90,140,65','nominaltiming');
   for(let i=0;i<3;i++){
    const frame=frames()[i];const image=new Image();image.src=new URL(frame.image,location.href).href;await image.decode();
    check(image.naturalWidth===1254&&image.naturalHeight===1254,'nativecanvas');
    const bytes=await(await fetch(image.src,{cache:'no-store'})).arrayBuffer();const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');check(hash===row.frames[i].sha256,'exactsourcehash');
   }
   for(const replay of [false,true]){
    if(!replay){selectFrame(0);await document.getElementById('animated-image').decode();}
    else check(state.frame===2&&!state.playing,'priorplay stoppedlast');
    const entry={id:row.id,replay,capture:!replay,start:performance.now(),transitions:[],pending:[],capture_errors:[]};
    active=entry;
    if(!replay){entry.transitions.push({index:0,phase:'F02',at:0,source:document.getElementById('animated-image').src});entry.pending.push(capture(entry,entry.id,0,0));}
    document.getElementById('play').click();
    for(let i=0;i<500&&state.playing;i++)await pause(3);
    check(!state.playing&&state.frame===2,'stoppedatF04');check(entry.stoppedAt!==undefined,'stop timestamp');
    active=null;await Promise.all(entry.pending);delete entry.pending;delete entry.capture;
    check(entry.capture_errors.length===0,'actualsource capture');
    check(entry.transitions.map(e=>e.phase).join(',')==='F02,F03,F04','exactphases no wrap');
    const times=entry.transitions.map(t=>t.at);entry.actual_exposure_ms=[times[1]-times[0],times[2]-times[1],entry.stoppedAt-times[2]];
    entry.nominal_exposure_ms=[90,140,65];entry.actual_total_ms=entry.stoppedAt;
    entry.timing_observation_supported=entry.actual_exposure_ms.every((t,i)=>Math.abs(t-entry.nominal_exposure_ms[i])<=35)&&Math.abs(entry.stoppedAt-295)<=60;
    entry.art_verdict='NOT_FROM_TIMER_TRACE';traces.push(entry);
   }
   check(document.getElementById('composite-preview-note').textContent.includes('診斷合成圖'),'diagnosticlabel');
   const im=document.getElementById('final-image');for(const diag of frames()[2].diagnostics){choose('inspection',diag.id);await im.decode();}
  }
  choose('version','R016-V002');document.querySelector('[data-direction="SE"]').click();choose('inspection','final');selectFrame(7);await document.getElementById('animated-image').decode();
  check(currentDirection().playback_mode!=='once','olddefaultmode');document.getElementById('play').click();await pause(130);
  check(state.playing&&state.frame===0,'oldF08wrappedtoF01');stop();
  selectFrame=originalSelect;stop=originalStop;
  choose('version','R039-CANDIDATE');document.querySelector('[data-direction="SE"]').click();choose('inspection','final');
  return {status:'PASS_ONCE_BEHAVIOR_AND_SOURCE_IDENTITIES',traces,captures,old_cycle_wrap:'PASS',prior_catalog_versions_identical:99,
   timer_scope:'Softwareobserved displayed-source transitions and stoppedstate, not human1xmotionacceptance',actual_primary_captures:captures.length};
 }.toString()+')('+JSON.stringify(expected)+')');
 const captures=report.captures;delete report.captures;fs.mkdirSync(base+'/checks/browser-captures',{recursive:true});
 report.captures=captures.map(row=>{const {data,...rest}=row;const file='checks/browser-captures/'+row.id+'-'+row.index+'.png';const bytes=Buffer.from(data,'base64');fs.writeFileSync(base+'/'+file,bytes);return {...rest,file,sha256:crypto.createHash('sha256').update(bytes).digest('hex')};});
 fs.writeFileSync(base+'/checks/playback-browser.json',JSON.stringify(report,null,2)+'\n');
 fs.writeFileSync(base+'/checks/playback-viewer.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 console.log(JSON.stringify({status:report.status,primary_captures:report.actual_primary_captures,traces:report.traces.map(t=>({id:t.id,replay:t.replay,total_ms:t.actual_total_ms,exposure_ms:t.actual_exposure_ms,timing_supported:t.timing_observation_supported})),old_cycle_wrap:report.old_cycle_wrap}));
}catch(error){fs.writeFileSync(base+'/checks/playback-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
