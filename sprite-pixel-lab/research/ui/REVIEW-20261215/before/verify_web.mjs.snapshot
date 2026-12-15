import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-pixel-lab/research/experiments/R001/checks';
const bounded=(promise,ms=20000)=>{let t;return Promise.race([promise,new Promise((_,j)=>{t=setTimeout(()=>j(Error('bounded browser timeout')),ms);})]).finally(()=>clearTimeout(t));};
const page=await openPage('http://127.0.0.1:8769/viewer/?qa='+Date.now());
const evaluate=async expression=>{const r=await bounded(page.call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true}));assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
try{
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  const report=await evaluate('('+async function(){
    const wait=ms=>new Promise(r=>setTimeout(r,ms)),check=(v,m)=>{if(!v)throw Error(m);};
    for(let i=0;i<100&&!window.pixelLab;i++)await wait(30);
    check(!!window.pixelLab,'pixel viewer ready');await wait(900);
    check(window.pixelLab.selected===7&&!window.pixelLab.playing,'actual once ends F08');
    check(window.pixelLab.phase(89)===0&&window.pixelLab.phase(90)===1,'nonuniform boundary');
    check(window.pixelLab.phase(745)===7&&window.pixelLab.phase(1490)===7,'once clamp');
    check(window.pixelLab.phase(745,true)===0,'explicit diagnostic loop');
    const d=window.pixelLab.data,rows=[];
    for(const variant of d.variants)for(const frame of variant.frames){
      const response=await fetch('../'+frame.output,{cache:'no-store'});check(response.ok,'derived image serves');
      const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');
      check(digest===frame.output_sha256,'served image matches frozen output');rows.push({output:frame.output,sha256:digest});
    }
    const slider=document.getElementById('frame');
    for(const bg of ['#000000','#eeeeee']){
      const el=document.getElementById('bg');el.value=bg;el.dispatchEvent(new Event('change'));
      for(let i=0;i<8;i++){
        slider.value=i;slider.dispatchEvent(new Event('input'));
        const native=document.getElementById('native');await native.decode();
        check(native.naturalWidth===320&&native.naturalHeight===190,'actual native framebuffer');
        check(native.src.includes((bg==='#000000'?'dark':'light')+'-F'+String(i+1).padStart(2,'0')),'matching native background/frame');
      }
    }
    slider.value=4;slider.dispatchEvent(new Event('input'));
    check(document.body.textContent.includes('作者尚未驗收'),'owner label');
    return {status:'PASS',served_pngs:rows,manual_frames:16,once_745ms:true,explicit_loop:true,source_art_acceptance:false};
  }.toString()+')()');
  fs.writeFileSync(base+'/viewer-desktop.png',Buffer.from((await page.call('Page.captureScreenshot',{format:'png'})).data,'base64'),{flag:'wx'});
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  report.mobile=await evaluate("new Promise(r=>setTimeout(()=>r({no_overflow:document.documentElement.scrollWidth<=innerWidth,integer_scales:[...document.querySelectorAll('canvas')].map(c=>c.getBoundingClientRect().width/128),native_scale:document.getElementById('native').getBoundingClientRect().width/320}),100))");
  assert(report.mobile.no_overflow);assert(report.mobile.integer_scales.every(Number.isInteger));assert(Number.isInteger(report.mobile.native_scale));
  fs.writeFileSync(base+'/browser.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify({status:'PASS',served_pngs:report.served_pngs.length,manual_frames:report.manual_frames,mobile:report.mobile}));
}catch(e){fs.writeFileSync(base+'/browser-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(e)},null,2)+'\n',{flag:'wx'});throw e;}finally{await page.close();}

const reader=await openPage('http://127.0.0.1:8769/devlogs/?qa='+Date.now());
try{
  const r=await bounded(reader.call('Runtime.evaluate',{expression:'('+async function(){
    const s=stories.find(s=>s.number===1);if(!s||s.status!=='draft')throw Error('X001 draft');
    const search=document.getElementById('search');search.value='衣服';search.dispatchEvent(new Event('input'));
    const found=[...document.querySelectorAll('.topic')].filter(e=>!e.hidden);if(found.length!==1)throw Error('search');
    const topic=found[0];topic.open=true;const rows=[];
    for(const [i,im] of [...topic.querySelectorAll('img')].entries()){
      im.loading='eager';await im.decode();if(im.naturalWidth!==1080||im.naturalHeight!==1350)throw Error('card dimensions');
      const response=await fetch(im.src,{cache:'no-store'});if(!response.ok)throw Error('card HTTP');
      const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await response.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');
      if(digest!==s.images[i].sha256)throw Error('card source hash');rows.push(digest);
    }
    if(rows.length!==6)throw Error('six cards');
    let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copied=t;}},configurable:true});
    for(let i=0;i<3;i++){topic.querySelector('[data-copy="1-thread-'+i+'"]').click();await new Promise(r=>setTimeout(r,20));if(copied!==s.threads[i])throw Error('exact Threads copy');}
    return {status:'PASS',post:'X001',publication_status:'draft',cards:rows,search:true,exact_threads_copy:3,owner_review:'NOT_REVIEWED'};
  }.toString()+')()',awaitPromise:true,returnByValue:true}));assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));
  fs.writeFileSync(base+'/devlog-browser.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({status:'PASS',post:'X001',cards:6,copy:3}));
}finally{await reader.close();}
