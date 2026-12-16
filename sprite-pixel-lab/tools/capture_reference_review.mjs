import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8769/viewer/?reference-review='+Date.now()+'#experiment=R013&variant=1-BOX&zoom=4');
try{
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  const r=await page.call('Runtime.evaluate',{expression:'('+async function(){
    for(let i=0;i<120&&!window.spriteReviewApp;i++)await new Promise(r=>setTimeout(r,30));
    if(!window.spriteReviewApp)throw Error('viewer not loaded');
    await spriteReviewApp.render();return {state:spriteReviewApp.state,assets:spriteReviewApp.displayed,title:document.getElementById('case-title').textContent,badges:[...document.querySelectorAll('#comparison .badge')].map(e=>e.textContent),conclusion:document.getElementById('case-conclusion').textContent};
  }.toString()+')()',awaitPromise:true,returnByValue:true});
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));assert.equal(r.result.value.state.id,'R013');assert(r.result.value.badges.every(v=>v.includes('作者尚未驗收')));
  fs.writeFileSync('sprite-pixel-lab/research/ui/REVIEW-20261216/checks/R013-visual-readback.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});
  const shot=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync('sprite-pixel-lab/research/ui/REVIEW-20261216/screenshots/R013-desktop.png',Buffer.from(shot.data,'base64'),{flag:'wx'});
  console.log('R013 visual readback PASS');
}finally{await page.close();}
