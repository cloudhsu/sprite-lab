// Actual owned-browser playback traces and screenshots; not owner acceptance.
import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./checks/browser-live-A01/',import.meta.url);
if(fs.existsSync(out))throw Error('Keep previous browser evidence');fs.mkdirSync(out,{recursive:true});
const results=[];
for(const [action,version,direction,loop,frames]of [
 ['atk02','ATLAS-ATK02-C019','NW',false,['F01','F02','F03','F04','F05','F06']],
 ['idle','ATLAS-IDLE-P020','W',true,['F01','F02','F03','F04','F01','F02','F03','F04']],
 ['idle','ATLAS-IDLE-P020','NW',true,['F01','F02','F03','F04','F01','F02','F03','F04']]]){
 const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?review=live-motion#'+new URLSearchParams({action,version,direction,frame:'F01',inspection:'selected'}));
 try{
  await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1400,deviceScaleFactor:1,mobile:false});
  let r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
   if(!window.poseViewer)throw Error('Viewer not ready');const $=id=>document.getElementById(id);
   $('ground').checked=false;$('ground').dispatchEvent(new Event('change'));$('loop').checked=${loop};
   $('result-scene').style.width='418px';$('result-scene').style.height='418px';
   await poseViewer.play();return {version:$('version').value,direction:$('direction').value};
  })()`});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));
  const captures=[];
  for(let i=0;i<frames.length;i++){
   const phase=frames[i];r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
    const start=performance.now();while(document.getElementById('frame').value!==${JSON.stringify(phase)}){if(performance.now()-start>4500)throw Error('Missing phase');await new Promise(r=>setTimeout(r,12));}
    const s=document.getElementById('result-scene').getBoundingClientRect();return {frame:document.getElementById('frame').value,now:performance.now(),rect:{x:s.x+scrollX,y:s.y+scrollY,width:s.width,height:s.height,scale:1}};
   })()`});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));
   const state=r.result.value;
   const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:state.rect});
   const file=`${action}-${direction}-${String(i+1).padStart(2,'0')}-${phase}.png`;fs.writeFileSync(new URL(file,out),Buffer.from(shot.data,'base64'));captures.push({...state,file});
  }
  if(!loop)await new Promise(r=>setTimeout(r,180));
  r=await call('Runtime.evaluate',{returnByValue:true,expression:`({trace:poseViewer.trace,playing:poseViewer.playing,frame:document.getElementById('frame').value})`});
  if(!loop&&(r.result.value.playing||r.result.value.frame!=='F06'))throw Error('Once playback failed');
  if(loop&&new Set(r.result.value.trace.map(t=>t.cycle).filter(c=>c!==undefined)).size<2)throw Error('Two actual cycles not observed');
  results.push({action,version,direction,loop,captures,...r.result.value,display:'418x418 CSS px at deviceScaleFactor1'});
  await call('Runtime.evaluate',{expression:'poseViewer.stop()'});
 }finally{await close();}
}
fs.writeFileSync(new URL('receipt.json',out),JSON.stringify({status:'PASS_ACTUAL_BROWSER_PLAYBACK_AND_NATIVE_SCALE_CAPTURES_NOT_ART_ACCEPTANCE',recorded_at_utc:new Date().toISOString(),results,limits:'Program timing and ordered captures support review; subjective game-scale readability and author acceptance remain separate.'},null,2)+'\n');
console.log(JSON.stringify({status:'PASS_LIVE_BROWSER_PLAYBACK',clips:results.length,screenshots:results.reduce((n,r)=>n+r.captures.length,0)}));
