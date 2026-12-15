import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const checks='sprite-pixel-lab/research/experiments/R002/checks';
const bounded=(p,ms=18000)=>{let t;return Promise.race([p,new Promise((_,j)=>{t=setTimeout(()=>j(Error('browser wait exceeded')),ms);})]).finally(()=>clearTimeout(t));};
const evaluate=async(page,fn)=>{const r=await bounded(page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true}));assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
const page=await openPage('http://127.0.0.1:8769/viewer/?native=R002-R003&qa='+Date.now());
try{
  await page.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  const report=await evaluate(page,async()=>{
    const wait=ms=>new Promise(r=>setTimeout(r,ms)),check=(v,m)=>{if(!v)throw Error(m);};
    for(let i=0;i<100&&(!window.nativePaintings||!window.pixelLab);i++)await wait(30);
    check(!!window.nativePaintings,'native paintings loaded');const rows=[];
    for(const study of window.nativePaintings.data.studies)for(const variant of study.variants){
      for(const asset of [...variant.stages,...variant.layers]){const r=await fetch(asset.path,{cache:'no-store'});check(r.ok,'native asset HTTP');}
      const src=await(await fetch(variant.source,{cache:'no-store'})).json();check(src.canvas[0]===128&&src.canvas[1]===128,'actual native grid');
      const final=variant.stages.find(x=>x.label==='final');const image=new Image();image.src=final.path;await image.decode();check(image.naturalWidth===128&&image.naturalHeight===128,'native source dimensions');
      rows.push({round:study.id,revision:variant.id,height:variant.height_px,operations:variant.operations,layers:variant.layers.length});
    }
    for(const rev of ['A01','A02','latest'])for(const stage of ['01-base','02-shading','03-details','final']){
      document.getElementById('paint-revision').value=rev;document.getElementById('paint-stage').value=stage;await window.nativePaintings.render();
      check(document.querySelectorAll('#paint-panels canvas').length===2,'two matching stage panels');
    }
    document.getElementById('paint-revision').value='latest';document.getElementById('paint-stage').value='final';await window.nativePaintings.render();
    check(document.getElementById('paint-panels').textContent.includes('A03'),'latest Q revision shown');
    await wait(800);check(window.pixelLab.selected===7&&!window.pixelLab.playing,'old R001 once unaffected');
    return {status:'PASS',native_candidates:rows,stage_selections:12,old_R001_once_preserved:true,owner_review:'NOT_REVIEWED'};
  });
  fs.writeFileSync(checks+'/native-viewer-desktop.png',Buffer.from((await page.call('Page.captureScreenshot',{format:'png'})).data,'base64'),{flag:'wx'});
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  report.mobile=await evaluate(page,async()=>{await window.nativePaintings.render();return {no_overflow:document.documentElement.scrollWidth<=innerWidth,integer_scales:[...document.querySelectorAll('#paint-panels canvas')].map(c=>c.getBoundingClientRect().width/128)};});
  assert(report.mobile.no_overflow&&report.mobile.integer_scales.every(Number.isInteger));
  fs.writeFileSync(checks+'/native-viewer.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({native_viewer:'PASS',candidates:5,mobile:true}));
}finally{await page.close();}

const registry=JSON.parse(fs.readFileSync('lab-registry.json','utf8')),results=[];
for(const lab of registry.labs){
  const reader=await openPage('file:///D:/Cloud/sprite-lab/'+lab.devlog_web+'?qa='+Date.now());
  try{
    const result=await evaluate(reader,async()=>{
      const check=(v,m)=>{if(!v)throw Error(m);};const boxes=[...document.querySelectorAll('input[data-platform]')];check(boxes.length===stories.length*3,'three platforms per article');
      const observed={facebook:0,instagram:0,threads:0};
      for(const s of stories){const inputs=[...document.querySelectorAll(`input[data-post="${s.number}"][data-platform]`)];check(inputs.map(i=>i.dataset.platform).join(',')==='facebook,instagram,threads','FB/IG/Threads order');
        for(const input of inputs){check(input.checked===(s.status==='published'&&s.published_platforms.includes(input.dataset.platform)),'ledger platform projection');if(input.checked)observed[input.dataset.platform]++;}}
      if(stories.some(s=>s.post_id==='P001'))check(Object.values(observed).every(n=>n===0),'Pose reset all platforms');
      let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copied=t;}},configurable:true});
      if(stories.some(s=>s.post_id==='X001')){
        const s=stories.find(s=>s.post_id==='X001'),topic=document.querySelector('.topic[data-number="1"]');topic.open=true;
        check(s.title.includes('AI怎麼用像素工具'),'tutorial is number one');check(stories.find(s=>s.post_id==='X002').title.includes('衣服'),'old article is number two');
        check(s.instagram?.includes('128×128'),'IG caption present');check(!s.threads[2].includes('Instagram：'),'IG not leaking into Threads');
        const images=[...topic.querySelectorAll('img')];for(const im of images){im.loading='eager';await im.decode();check(im.naturalWidth===1080&&im.naturalHeight===1350,'six card dimensions');}
        check(images.length===6,'six cards');
        for(const key of ['1-fb','1-thread-0','1-thread-1','1-thread-2','1-ig']){topic.querySelector(`[data-copy="${key}"]`).click();await new Promise(r=>setTimeout(r,20));const kind=key.split('-');const expected=kind[1]==='fb'?s.facebook:kind[1]==='ig'?s.instagram:s.threads[Number(kind[2])];check(copied===expected,'exact platform copy');}
        const ig=topic.querySelector('input[data-platform="instagram"]');ig.checked=true;ig.dispatchEvent(new Event('change',{bubbles:true}));topic.querySelector('[data-publication-report="1"]').click();await new Promise(r=>setTimeout(r,30));check(copied.includes('新增待確認：Instagram'),'temporary checkbox report');check(s.status==='draft'&&s.published_platforms.length===0,'checkbox must not publish');
      }
      return {status:'PASS',articles:stories.length,checkboxes:boxes.length,published_by_platform:observed,tutorial:stories.some(s=>s.post_id==='X001')};
    });results.push({lab:lab.id,...result});
  }finally{await reader.close();}
}
fs.writeFileSync('docs/migrations/PUBLICATION-PLATFORMS-20261215/browser.json',JSON.stringify({status:'PASS',labs:results},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({publication_readers:'PASS',labs:results.length,records:results.reduce((n,r)=>n+r.articles,0),results}));
