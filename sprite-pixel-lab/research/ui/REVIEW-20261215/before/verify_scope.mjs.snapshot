import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const dest='sprite-pixel-lab/research/amendments/PIXEL-SCOPE-20261215';
const page=await openPage('http://127.0.0.1:8769/viewer/?scope=AI-PIXEL-'+Date.now());let timer;
const evaluate=async expression=>{const r=await Promise.race([page.call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true}),new Promise((_,j)=>{timer=setTimeout(()=>j(Error('scope browser timeout')),20000);})]).finally(()=>clearTimeout(timer));assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
try{
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  const report=await evaluate('('+async function(){
    const wait=ms=>new Promise(r=>setTimeout(r,ms)),check=(v,m)=>{if(!v)throw Error(m);};
    for(let i=0;i<100&&(!window.pixelReferenceBoard||!window.pixelLab);i++)await wait(40);
    check(window.pixelReferenceBoard?.ready,'reference catalog ready');
    check(document.querySelector('h1').textContent==='AI 像素繪圖工作流','current scope heading');
    const text=document.getElementById('workflow-definition').textContent;check(text.includes('0段')&&text.includes('正面初稿')&&text.includes('穩定後八向'),'truthful stage flow');
    const board=window.pixelReferenceBoard,counts={};check(board.cards.length===9,'nine reference games');
    const images=[...document.querySelectorAll('#reference-cards img')];for(const im of images)im.loading='eager';
    const imageResults=await Promise.all(images.map(async im=>{
      let t;const loaded=await Promise.race([im.decode().then(()=>true).catch(()=>false),new Promise(r=>{t=setTimeout(()=>r(false),7000);})]).finally(()=>clearTimeout(t));
      return {src:im.src,loaded,width:im.naturalWidth,height:im.naturalHeight};
    }));
    for(const era of ['NES','SNES','LATER','all']){const el=document.getElementById('reference-era');el.value=era;el.dispatchEvent(new Event('change'));counts[era]=board.cards.filter(c=>!c.hidden).length;}
    check(counts.NES===2&&counts.SNES===3&&counts.LATER===4&&counts.all===9,'reference period filters');
    for(const item of board.data.items){const image=imageResults.find(r=>r.src===item.image_url);if(image?.loaded)check(image.width===item.measured_asset_dimensions[0]&&image.height===item.measured_asset_dimensions[1],'actual external asset dimensions');}
    const checks=[];
    for(const url of ['../EXPERIMENT_DEFINITION.md','../STYLE_TARGET.md','../METHOD.md','../EXPERIMENT_PLAN.md']){const response=await fetch(url,{cache:'no-store'});check(response.ok,'definition source serves');checks.push(url);}
    await wait(800);check(window.pixelLab.selected===7&&!window.pixelLab.playing,'historical once playback retained');
    document.getElementById('frame').value=4;document.getElementById('frame').dispatchEvent(new Event('input'));
    check(window.pixelLab.selected===4,'historical manual frame retained');
    return {status:'PASS',scope:'Definition/reference projection, not new pixel artwork',reference_counts:counts,external_images:imageResults,
      reference_source_sha256:board.data.source_sha256,served_definition_files:checks,new_generation_calls:0,owner_art_review:'NOT_REVIEWED',old_R001_playback_retained:true};
  }.toString()+')()');
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  report.mobile_no_horizontal_overflow=await evaluate('new Promise(r=>setTimeout(()=>r(document.documentElement.scrollWidth<=innerWidth),120))');assert(report.mobile_no_horizontal_overflow);
  fs.writeFileSync(dest+'/browser.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({status:'PASS',filters:report.reference_counts,external_images_loaded:report.external_images.filter(i=>i.loaded).length,mobile:true}));
}catch(error){fs.writeFileSync(dest+'/browser-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n',{flag:'wx'});throw error;}finally{clearTimeout(timer);await page.close();}
