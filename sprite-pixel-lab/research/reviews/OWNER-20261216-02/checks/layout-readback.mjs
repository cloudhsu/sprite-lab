import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';

const output='sprite-pixel-lab/research/reviews/OWNER-20261216-02/checks/layout-readback.json';
const page=await openPage('http://127.0.0.1:8769/viewer/?owner-preference='+Date.now()+'#experiment=R013&variant=2-BOX&zoom=4');
async function evaluate(fn){
  const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;
}
try{
  await evaluate(async()=>{for(let n=0;n<120&&!window.spriteReviewApp;n++)await new Promise(r=>setTimeout(r,30));if(!window.spriteReviewApp)throw Error('Viewer not ready');});
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
  const stacked=await evaluate(async()=>{
    await spriteReviewApp.selectCase('R013');await spriteReviewApp.update({variant:'2-BOX',zoom:4});
    const cards=[...document.querySelectorAll('#comparison .art-card')];
    return {variant:spriteReviewApp.state.variant,viewport:innerWidth,content:document.documentElement.scrollWidth,
      panels:cards.map((c,i)=>({title:c.querySelector('h2').textContent,badge:c.querySelector('.badge').textContent,
        top:c.getBoundingClientRect().top,bottom:c.getBoundingClientRect().bottom,...spriteReviewApp.displayed[i]}))};
  });
  assert(stacked.panels[1].top>=stacked.panels[0].bottom);
  assert(stacked.panels[0].title.startsWith('比較圖1｜'));
  assert(stacked.panels[1].title.startsWith('比較圖2｜'));
  assert(stacked.panels[1].path.endsWith('/ACCEPTED-B02/final.png'));
  assert.equal(stacked.panels[1].status,'PREFERRED');
  assert(stacked.panels[1].badge.includes('尚未確認接受'));
  assert(stacked.content<=stacked.viewport+1);
  const raw=await evaluate(async()=>{await spriteReviewApp.update({variant:'2-raw'});return spriteReviewApp.displayed;});
  assert(raw.every(p=>p.status==='NOT_REVIEWED'));
  await page.call('Emulation.setDeviceMetricsOverride',{width:1366,height:1000,deviceScaleFactor:1,mobile:false});
  const desktop=await evaluate(async()=>{await spriteReviewApp.update({variant:'2-BOX',zoom:4});return [...document.querySelectorAll('#comparison .art-card')].map((c,i)=>({title:c.querySelector('h2').textContent,...spriteReviewApp.displayed[i]}));});
  assert.deepEqual(desktop.map(x=>x.path),stacked.panels.map(x=>x.path));
  assert(desktop.every((x,i)=>x.title===stacked.panels[i].title));
  fs.writeFileSync(output,JSON.stringify({status:'PASS',stacked,raw,desktop},null,2)+'\n',{flag:'wx'});
  console.log('Stacked lower panel is comparison image 2 / B02 BOX, relative preference only; raw remains unreviewed.');
}finally{await page.close();}
