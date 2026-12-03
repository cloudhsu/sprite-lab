import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./checks/browser-controls-A04.json',import.meta.url);if(fs.existsSync(out))throw Error('Keep receipt');
const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?timing=1#action=idle&version=ATLAS-IDLE-D001&direction=NW&frame=F03&reference=motion');
const results=[];
try{
 for(const width of [1280,390]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:1200,deviceScaleFactor:1,mobile:false});
  const r=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,30));const $=id=>document.getElementById(id);$('reference-view').value='motion';$('reference-view').dispatchEvent(new Event('change'));await $('guide').decode();const color=$('guide').src;$('reference-view').value='line';$('reference-view').dispatchEvent(new Event('change'));await $('guide').decode();const line=$('guide').src;$('inspection').value='atlas';$('inspection').dispatchEvent(new Event('change'));await $('guide').decode();const atlas={reference:$('reference-view').value,source:$('guide').src,motionDisabled:$('reference-view').querySelector('option[value=motion]').disabled,lineDisabled:$('reference-view').querySelector('option[value=line]').disabled};$('inspection').value='selected';$('inspection').dispatchEvent(new Event('change'));return {atlas,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,reference:$('reference-view').value,color,line,n:generationMetrics.timing_seconds.builtin_wrapper.samples,title:$('generation-timing-title').textContent,tableRows:$('generation-timing-rows').rows.length,selected:$('version').value};})()`});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));const s=r.result.value;
  if(s.atlas.reference!=='guide'||!s.atlas.motionDisabled||!s.atlas.lineDisabled||!s.atlas.source.endsWith('volume-atlas.png')||s.scrollWidth>s.width||!s.color.endsWith('/F03/volume.png')||!s.line.endsWith('/F03/lineart.png')||!s.title.includes(s.n+'筆已返回樣本'))throw Error(JSON.stringify(s));results.push(s);
 }
 fs.writeFileSync(out,JSON.stringify({status:'PASS_ACTUAL_BROWSER_TIMING_AND_SEPARATE_3D_REFERENCES',results,owner_review:'NOT_REVIEWED'},null,2)+'\n');console.log(JSON.stringify({status:'PASS',sizes:results.map(x=>x.width),samples:results[0].n}));
}finally{await close();}
