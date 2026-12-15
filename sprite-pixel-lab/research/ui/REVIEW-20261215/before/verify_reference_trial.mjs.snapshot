import fs from 'node:fs';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const evaluate=async(page,fn)=>{const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
const path=process.argv[2]||'sprite-pixel-lab/research/experiments/R004/checks/browser.json',report={};
const postIds=process.argv.slice(3).length?process.argv.slice(3):['X003'];
const page=await openPage('http://127.0.0.1:8769/viewer/?trial='+Date.now()+'#reference-trial');
try{
  report.desktop=await evaluate(page,async()=>{
    const check=(x,m)=>{if(!x)throw Error(m);};
    for(let i=0;i<100&&!window.referenceTrial;i++)await new Promise(r=>setTimeout(r,50));
    check(!!window.referenceTrial,'new viewer module loaded');const results=[];
    for(const stage of ['raw','converted','retouched','protected']){
      document.getElementById('ref-stage').value=stage;await referenceTrial.render();const canvases=[...document.querySelectorAll('#reference-trial canvas')];
      check(canvases.length===3,'three comparisons');const sizes=canvases.map(c=>[c.width,c.height]);
      if(stage==='raw')check(JSON.stringify(sizes)===JSON.stringify([[1024,1536],[1254,1254],[128,128]]),'exact raw sizes');
      else check(sizes.every(s=>s[0]===128&&s[1]===128),'native128 canvases');
      results.push({stage,sizes,captions:[...document.querySelectorAll('#reference-trial article>p:first-of-type')].map(p=>p.textContent)});
    }
    const urls=referenceTrial.data.arms.flatMap(a=>[a.raw,a.converted,a.retouched,a.protected,...Object.values(a.links||{})]);
    for(const u of new Set(urls))check((await fetch(u)).ok,'local asset/link exists: '+u);
    check(document.getElementById('paint-status').textContent.includes('作者否決'),'old Q current rejection status');
    if(referenceTrial.data.current_owner_review_summary){check(referenceTrial.data.arms.find(a=>a.id==='A').owner_label.includes('不接受'),'A owner rejection');check(referenceTrial.data.arms.find(a=>a.id==='B').owner_label.includes('比較偏好'),'B owner comparative preference');check(referenceTrial.data.arms.find(a=>a.id==='B').owner_label.includes('尚未確認定稿'),'preference is not final acceptance');}
    return {results,links:new Set(urls).size};
  });
  report.newMethods=await evaluate(page,async()=>{
    const check=(x,m)=>{if(!x)throw Error(m);};for(let i=0;i<100&&!window.frontMethods;i++)await new Promise(r=>setTimeout(r,50));check(!!window.frontMethods,'new method viewer loaded');
    document.getElementById('method-guides').checked=false;const stages=[];
    for(const stage of ['base','shading','final']){document.getElementById('method-stage').value=stage;await frontMethods.render();const cs=[...document.querySelectorAll('#front-method-comparison canvas')];check(cs.length===3&&cs.every(c=>c.width===128&&c.height===128),'three native method canvases');const hashes=[];for(const c of cs){const digest=await crypto.subtle.digest('SHA-256',c.getContext('2d').getImageData(0,0,128,128).data);hashes.push([...new Uint8Array(digest)].map(x=>x.toString(16).padStart(2,'0')).join(''));}stages.push({stage,hashes});}
    check(stages.every(s=>s.hashes[0]===stages[0].hashes[0]&&s.hashes[1]===stages[0].hashes[1]),'conversion drafts stay fixed across drawing stages');check(new Set(stages.map(s=>s.hashes[2])).size===3,'native redraw stages are distinct');
    check(frontMethods.data.methods.find(m=>m.id==='REDRAW').stages.final.includes('/A02/'),'latest redraw A02');
    const urls=frontMethods.data.methods.flatMap(m=>[...Object.values(m.stages),...Object.values(m.links)]);for(const u of new Set(urls))check((await fetch(u)).ok,'new local method asset exists: '+u);
    document.getElementById('method-bg').value='#252b3a';document.getElementById('method-guides').checked=true;await frontMethods.render();const canvas=document.querySelector('#front-method-comparison canvas'),pixel=[...canvas.getContext('2d').getImageData(64,116,1,1).data];check(pixel.slice(0,3).join(',')==='223,130,116','nominal anchor guide rendered');
    document.getElementById('method-guides').checked=false;await frontMethods.render();const clear=[...document.querySelector('#front-method-comparison canvas').getContext('2d').getImageData(64,116,1,1).data];check(clear.slice(0,3).join(',')==='37,43,58','guides toggle leaves clean dark background');
    return {methods:frontMethods.data.methods.map(m=>m.id),stages,links:new Set(urls).size,guides:true};
  });
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  report.mobile=await evaluate(page,async()=>{await referenceTrial.render();await frontMethods.render();return {viewport:innerWidth,content:document.documentElement.scrollWidth,canvasWidths:[...document.querySelectorAll('#reference-trial canvas,#front-method-comparison canvas')].map(c=>c.getBoundingClientRect().width)};});
  assert(report.mobile.canvasWidths.every(w=>w<=354),'mobile canvases fit');
  assert(report.mobile.content<=report.mobile.viewport+1,'mobile page has no horizontal overflow');
}finally{await page.close();}
const reader=await openPage('http://127.0.0.1:8769/devlogs/?trial='+Date.now());
try{
  await reader.call('Runtime.evaluate',{expression:'window.examplePostIds='+JSON.stringify(postIds)});
  report.devlog=await evaluate(reader,async()=>{
    const check=(x,m)=>{if(!x)throw Error(m);},results=[];
    for(const postId of window.examplePostIds){const story=stories.find(s=>s.post_id===postId);check(!!story,'new post indexed');
    const n=story.number,topic=document.querySelector(`.topic[data-number="${n}"]`);check(!!topic,'new post DOM');topic.open=true;
    const images=[...topic.querySelectorAll('img')];for(const im of images){im.loading='eager';await im.decode();check(im.naturalWidth===1080&&im.naturalHeight===1350,'card dimensions');}check(images.length===6,'six cards');
    let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{copied=t;}},configurable:true});
    for(const key of [`${n}-fb`,`${n}-thread-0`,`${n}-thread-1`,`${n}-thread-2`,`${n}-ig`]){topic.querySelector(`[data-copy="${key}"]`).click();await new Promise(r=>setTimeout(r,20));const parts=key.split('-'),expected=parts[1]==='fb'?story.facebook:parts[1]==='ig'?story.instagram:story.threads[Number(parts[2])];check(copied===expected,'exact platform text copy');}
    const boxes=[...topic.querySelectorAll('input[data-platform]')];check(boxes.length===3&&boxes.every(x=>!x.checked),'three unpublished platforms');
    document.getElementById('search').value=story.title;document.getElementById('search').dispatchEvent(new Event('input',{bubbles:true}));
    check(topic.style.display!=='none'&&!topic.hidden,'search finds '+postId);results.push({postId,posts:stories.length,images:images.length,platforms:boxes.map(x=>x.dataset.platform),status:story.status,copyButtons:5});
    document.getElementById('search').value='';document.getElementById('search').dispatchEvent(new Event('input',{bubbles:true}));}
    return results;
  });
}finally{await reader.close();}
fs.writeFileSync(path,JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({viewer:'PASS',stages:4,links:report.desktop.links,devlog:report.devlog,mobile:report.mobile}));
