import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R051';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=R051-'+Date.now()+'#version=R051-INTEGRATED&direction=NW&frame=0&inspection=final');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});await call('Network.setCacheDisabled',{cacheDisabled:false});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const check=(v,m)=>{if(!v)throw Error(m)},pause=ms=>new Promise(r=>setTimeout(r,ms)),choose=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change'));};
  for(let i=0;i<300&&(typeof state==='undefined'||state.version!=='R051-INTEGRATED');i++)await pause(30);check(state.version==='R051-INTEGRATED','version');let finalDecodes=0,guideDecodes=0,lineDecodes=0,poseChecks=0,groundChecks=0;const phases=[],playback=[];
  const cycles=async(mode)=>{
   stop();selectFrame(0);choose('speed','1');const originalSelect=selectFrame,originalStop=stop,trace=[{frame:0,t:performance.now()}];let terminal=null;
   selectFrame=function(...args){const r=originalSelect(...args);if(state.playing)trace.push({frame:state.frame,t:performance.now()});return r;};
   stop=function(...args){const was=state.playing;const r=originalStop(...args);if(was)terminal={frame:state.frame,t:performance.now()};return r;};
   document.getElementById('play').click();for(let n=0;n<350&&(mode==='once'?state.playing:trace.length<9);n++)await pause(10);
   let result;
   if(mode==='once'){check(!state.playing&&terminal&&terminal.frame===7,'stopF08');check(trace.map(v=>v.frame).join(',')==='0,1,2,3,4,5,6,7','onceorder');const elapsed=terminal.t-trace[0].t;check(Math.abs(elapsed-745)<150,'oncetime');result={mode,order:trace.map(v=>v.frame),terminal_frame:terminal.frame,terminal_playing:state.playing,elapsed_ms:elapsed,last_exposure_ms:terminal.t-trace[7].t,intervals_ms:trace.slice(1).map((v,i)=>v.t-trace[i].t)};}
   else{check(state.playing&&trace.length>=9,'loopcontinues');const cycle=trace.slice(0,9);check(cycle.map(v=>v.frame).join(',')==='0,1,2,3,4,5,6,7,0','looporder');const elapsed=cycle[8].t-cycle[0].t;check(Math.abs(elapsed-745)<150,'looptime');result={mode,order:cycle.map(v=>v.frame),still_playing_before_manual_stop:true,elapsed_ms:elapsed};originalStop();}
   selectFrame=originalSelect;stop=originalStop;return result;
  };
  for(const version of ['R051-CONTROL','R051-INTEGRATED']){
   choose('version',version);
   for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
    document.querySelector('[data-direction="'+direction+'"]').click();document.getElementById('scene-panel').open=true;check(frames().length===8&&canPlay()&&currentDirection().playback_mode==='once','fullonce');check(frames().map(v=>v.duration_ms).join(',')==='90,90,140,65,65,95,110,90','durations');
    const layerCounts=[];
    for(let i=0;i<8;i++){
     selectFrame(i);choose('inspection','final');await document.getElementById('final-image').decode();finalDecodes++;const f=frames()[i];check(f.id==='F'+String(i+1).padStart(2,'0'),'phase');check(document.querySelectorAll('#layers .layer-card').length===f.layers.length,'actuallayers');layerCounts.push(f.layers.length);
     await updateMotionReference(currentVersion(),f,frames()[0]);const svg=document.querySelector('svg.motion-reference-overlay'),line=svg.querySelector('line');check(line&&Number(line.getAttribute('y1'))===f.motion_reference.ground_y&&svg.dataset.frame===f.id&&svg.dataset.version===version,'actualground');check(svg.getAttribute('viewBox')==='0 0 1254 1254'&&svg.style.display==='block','groundcanvas');groundChecks++;
     for(let n=0;n<200&&(poseViewer.canvas.dataset.frame!==f.id||poseViewer.canvas.dataset.version!==version||poseViewer.canvas.dataset.direction!==direction);n++)await pause(10);
     check(!poseViewer.panel.hidden&&!poseViewer.canvas.dataset.error&&poseViewer.canvas.dataset.frame===f.id&&poseViewer.canvas.dataset.version===version&&poseViewer.canvas.dataset.direction===direction&&poseViewer.count>0,'actual3D '+version+direction+f.id);check(poseViewer.defaultYaw===poseViewer.camera.views[direction],'directioncamera');poseChecks++;
     if(version==='R051-INTEGRATED'){
      for(const [id,kind] of [['history-guide','color'],['history-lineart','line']]){check(f.diagnostics.some(v=>v.id===id),'referenceoption '+id);choose('inspection',id);await document.getElementById('final-image').decode();if(kind==='color')guideDecodes++;else lineDecodes++;}choose('inspection','final');
     }
    }
    phases.push({version,direction,frames:8,layer_counts:layerCounts,ground_y:frames()[0].motion_reference.ground_y,threeD_direction_yaw:poseViewer.defaultYaw});playback.push({version,direction,...await cycles('once')});
   }
  }
  choose('version','R051-INTEGRATED-LOOP');
  for(const direction of ['N','NE','E','SE','S','SW','W','NW']){document.querySelector('[data-direction="'+direction+'"]').click();check(frames().length===8&&currentDirection().playback_mode==='loop','diagnosticmode');for(let i=0;i<8;i++){selectFrame(i);choose('inspection','final');await document.getElementById('final-image').decode();finalDecodes++;}playback.push({version:'R051-INTEGRATED-LOOP',direction,...await cycles('loop')});}
  choose('version','R051-INTEGRATED');document.querySelector('[data-direction="NW"]').click();selectFrame(2);choose('inspection','final');document.getElementById('scene-panel').open=true;for(let n=0;n<200&&(poseViewer.canvas.dataset.frame!=='F03'||poseViewer.canvas.dataset.version!==state.version);n++)await pause(10);poseViewer.draw();
  const gl=poseViewer.gl,buffer=new Uint8Array(poseViewer.canvas.width*poseViewer.canvas.height*4);gl.readPixels(0,0,poseViewer.canvas.width,poseViewer.canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,buffer);let nonbackground=0;for(let i=0;i<buffer.length;i+=4)if(Math.min(buffer[i],buffer[i+1],buffer[i+2])<200)nonbackground++;check(nonbackground>100,'3Dactualraster');document.getElementById('scene-panel').scrollIntoView({block:'start'});
  return {status:'PASS_ALL8_SOURCE_VIEWS_ONCE_AND_DIAGNOSTIC_LOOP',final_image_decodes:finalDecodes,color_guide_decodes:guideDecodes,lineart_decodes:lineDecodes,actual3D_phase_checks:poseChecks,actual_ground_line_checks:groundChecks,phases,playback,once_runs:16,diagnostic_loop_runs:8,configured_duration_ms:745,timing_tolerance_ms:150,retained_six_directions_marked:true,threeD_sample_nonbackground_pixels:nonbackground,scope:'Sourceimage/guide decode,actual3Dmetadataandrender,software callbacks/terminalstate,notGPUmotionvideo orsubjective1x artacceptance',owner:'NOT_REVIEWED',live1x:'UNKNOWN'};
 }.toString()+')()');
 fs.writeFileSync(base+'/checks/viewer-3D.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true);fs.writeFileSync(base+'/checks/viewer-mobile.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 report.mobile_width=390;report.mobile_no_horizontal_overflow=true;fs.writeFileSync(base+'/checks/viewer-browser.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({status:report.status,final_decodes:report.final_image_decodes,guide_decodes:report.color_guide_decodes,lineart_decodes:report.lineart_decodes,pose_checks:report.actual3D_phase_checks,ground_checks:report.actual_ground_line_checks,once_runs:report.once_runs,loop_runs:report.diagnostic_loop_runs}));
}catch(e){fs.writeFileSync(base+'/checks/viewer-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
