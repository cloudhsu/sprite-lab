// Actual browser playback and native CSS-size evidence; owned tab only.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./checks/browser-stage-A02/',import.meta.url);if(fs.existsSync(out))throw Error('Keep prior');fs.mkdirSync(out,{recursive:true});
const rows=[];
for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
 const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?timing=1#action=idle&version=ATLAS-IDLE-D001&direction='+direction+'&frame=F01');
 try{
  await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1400,deviceScaleFactor:1,mobile:false});
  const r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,30));if(!window.poseViewer)throw Error('Viewer failed');
   const $=id=>document.getElementById(id);$('ground').checked=false;$('loop').checked=true;$('ground').dispatchEvent(new Event('change'));$('result-scene').style.width='418px';$('result-scene').style.height='418px';
   await poseViewer.play();await new Promise(r=>setTimeout(r,1200));const rect=$('result-scene').getBoundingClientRect();return {version:$('version').value,direction:$('direction').value,frame:$('frame').value,rect:{x:rect.x+scrollX,y:rect.y+scrollY,width:rect.width,height:rect.height,scale:1},timingSamples:generationMetrics.timing_seconds.builtin_wrapper.samples};
  })()`});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const state=r.result.value;if(state.version!=='ATLAS-IDLE-D001'||state.direction!==direction||state.frame!=='F03')throw Error('Wrong native peak');
  const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:state.rect});const file='idle-'+direction+'-actual-peak.png';fs.writeFileSync(new URL(file,out),Buffer.from(shot.data,'base64'));
  const trace=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{await new Promise(r=>setTimeout(r,1000));const t=poseViewer.trace;poseViewer.stop();return t;})()`});const events=trace.result.value;if(!events.some(e=>e.cycle>=1))throw Error('No actual repeated cycle');rows.push({...state,file,trace:events});
 }finally{await close();}
}
for(const [version,last,expected]of [['ATLAS-ATK03-C030','F07',7],['COMBO-ATK123-C030','F19',19]]){
 const {call,close}=await openPage('http://127.0.0.1:8767/viewer/#action=atk03&version='+version+'&direction=NW&frame=F01');
 try{
  await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1400,deviceScaleFactor:1,mobile:false});
  const r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,30));const $=id=>document.getElementById(id);$('loop').checked=false;$('ground').checked=false;$('ground').dispatchEvent(new Event('change'));$('result-scene').style.width='418px';$('result-scene').style.height='418px';await poseViewer.play();await new Promise(r=>setTimeout(r,2400));const rect=$('result-scene').getBoundingClientRect();return {version:$('version').value,frame:$('frame').value,playing:poseViewer.playing,trace:poseViewer.trace,rect:{x:rect.x+scrollX,y:rect.y+scrollY,width:rect.width,height:rect.height,scale:1}};})()`});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const state=r.result.value;
  if(state.playing||state.frame!==last||new Set(state.trace.map(e=>e.frame)).size!==expected)throw Error('Wrong once trace '+JSON.stringify(state));
  const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:state.rect});const file=version+'-actual-final.png';fs.writeFileSync(new URL(file,out),Buffer.from(shot.data,'base64'));rows.push({...state,file});
 }finally{await close();}
}
fs.writeFileSync(new URL('receipt.json',out),JSON.stringify({status:'PASS_ACTUAL_PLAYBACK_TRACE_NOT_ART_ACCEPTANCE',created_at_utc:new Date().toISOString(),idle_directions:8,chain_exposures:19,rows,display:'418 CSS pixels deviceScale1; no screenshot resize',owner_review:'NOT_REVIEWED'},null,2)+'\n');console.log(JSON.stringify({status:'PASS',idle8:true,combo19:true,captures:rows.length}));
