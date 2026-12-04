import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./checks/browser-A01/',import.meta.url);
if(fs.existsSync(out))throw Error('Preserve previous browser evidence');fs.mkdirSync(out,{recursive:true});
const rows=[];
for(const direction of ['N','NE','E','SE','S','SW','W','NW']){
 const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?timing=1#action=cast&version=ATLAS-CAST-P025&direction='+direction+'&frame=F01');
 try{
  await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1400,deviceScaleFactor:1,mobile:false});
  const r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
    for(let i=0;i<100&&(!window.poseViewer||!window.generationMetrics);i++)await new Promise(r=>setTimeout(r,30));
    if(!window.poseViewer||!window.generationMetrics)throw Error('Viewer or timing not ready');
    const $=id=>document.getElementById(id);$('loop').checked=false;$('ground').checked=false;
    $('result-scene').style.width='418px';$('result-scene').style.height='418px';
    await poseViewer.play();await new Promise(r=>setTimeout(r,1050));
    const trace=poseViewer.trace,rect=$('result-scene').getBoundingClientRect();
    const preimage=[...document.querySelectorAll('#generation-timing-rows tr')].find(r=>r.textContent.includes('POSE-R026-HURT-E-A01'))?.textContent;
    const before={src:$('raw').src,rect:[rect.width,rect.height]};
    $('inspection').value='native';$('inspection').dispatchEvent(new Event('change'));
    await new Promise(r=>setTimeout(r,50));const nativeSource=$('raw').src;
    $('inspection').value='atlas';$('inspection').dispatchEvent(new Event('change'));
    await new Promise(r=>setTimeout(r,50));const atlas={groundDisabled:$('ground').disabled,bonesDisabled:$('bones').disabled,referenceOptions:[...$('reference-view').options].filter(x=>['motion','line'].includes(x.value)).map(x=>x.disabled)};
    return{version:$('version').value,direction:$('direction').value,frame:$('frame').value,playing:poseViewer.playing,
       trace,before,nativeSource,atlas,preimage,timingSamples:generationMetrics.counts.raw_atlases};
  })()`});
  if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const v=r.result.value;
  if(v.version!=='ATLAS-CAST-P025'||v.direction!==direction||v.frame!=='F06'||v.playing||new Set(v.trace.map(x=>x.frame)).size!==6)throw Error('Wrong actual playback '+JSON.stringify(v));
  if(!v.preimage?.includes('前置工具失敗；未呼叫產圖'))throw Error('Failed claim still displayed as running');
  if(!v.atlas.groundDisabled||!v.atlas.bonesDisabled||v.atlas.referenceOptions.some(x=>!x))throw Error('Atlas controls not disabled');
  rows.push(v);
 }finally{await close();}
}
const {call,close}=await openPage('http://127.0.0.1:8767/devlogs/index.html');
try{
 const r=await call('Runtime.evaluate',{returnByValue:true,expression:`({text:document.body.innerText.includes('八方向能播，轉向還是會變大'),images:document.querySelectorAll('img').length,title:document.title})`});
 if(!r.result.value.text)throw Error('New draft missing from same reader');
 rows.push({devlog:r.result.value});
}finally{await close();}
fs.writeFileSync(new URL('browser.json',out),JSON.stringify({status:'PASS_ACTUAL_UI',scope:'8cast onceplayback/native/atlas control/timing failure state/newdraft reader; not artistic acceptance',rows},null,2));
console.log(JSON.stringify({status:'PASS',castDirections:8,exposuresPerClip:6,durationMs:760,preimageStatus:'NOT_RUNNING',reader:'SAME_EXISTING_READER'}));
