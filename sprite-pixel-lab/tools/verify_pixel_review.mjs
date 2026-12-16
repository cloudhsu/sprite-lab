import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const output=process.argv[2]||'sprite-pixel-lab/research/ui/REVIEW-20261215/checks/browser.json';
fs.mkdirSync(path.dirname(output),{recursive:true});
const screenshotDir=path.join(path.dirname(output),'../screenshots',path.basename(output,'.json'));
fs.mkdirSync(screenshotDir,{recursive:true});
const report={};
async function evaluate(page,fn){const r=await page.call('Runtime.evaluate',{expression:'('+fn.toString()+')()',awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
async function ready(page){return evaluate(page,async()=>{for(let i=0;i<120&&!window.spriteReviewApp;i++)await new Promise(r=>setTimeout(r,50));if(!window.spriteReviewApp)throw Error(document.getElementById('load-error')?.textContent||'app not ready');return true;});}
async function screenshot(page,name){const result=await page.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(screenshotDir+'/'+name+'.png',Buffer.from(result.data,'base64'),{flag:'wx'});}
const page=await openPage('http://127.0.0.1:8769/viewer/?review='+Date.now());
try{
  await ready(page);await page.call('Emulation.setDeviceMetricsOverride',{width:1366,height:1000,deviceScaleFactor:1,mobile:false});
  report.baseline=await evaluate(page,async()=>{const app=window.spriteReviewApp;await app.render();const cards=[...document.querySelectorAll('.art-card')];return {case:app.state.id,panels:cards.length,labels:cards.map(c=>c.querySelector('.badge').textContent),dimensions:[...document.querySelectorAll('.asset-dims>span')].map(e=>e.textContent),canvases:[...document.querySelectorAll('#comparison canvas')].map(c=>[c.width,c.height]),catalogCount:app.catalog.cases.length};});
  assert.equal(report.baseline.case,'baseline');assert.equal(report.baseline.panels,2);assert(report.baseline.labels.every(s=>s.includes('作者接受')));assert.deepEqual(report.baseline.canvases,[[1254,1254],[128,128]]);await screenshot(page,'baseline-desktop');
  report.cases=await evaluate(page,async()=>{
    const app=window.spriteReviewApp,check=(x,m)=>{if(!x)throw Error(m);},results=[];
    for(const id of ['R014','R015','R016','R017','R018','R019','R020','R013','R010','R009','R008','R006','R007','R004','R005','R002-R003'].filter(id=>app.catalog.cases.some(c=>c.id===id))){
      await app.selectCase(id);const c=app.catalog.cases.find(c=>c.id===id),variants=c.choices.length?c.choices:[{id:''}];
      for(const variant of variants){if(variant.id)await app.update({variant:variant.id,stage:'final'});const panels=[...document.querySelectorAll('#comparison .art-card')];check(panels.length===2,id+' has exactly one pair');const badges=panels.map(c=>c.querySelector('.badge').textContent);results.push({id,variant:variant.id,badges,images:app.displayed.map(x=>x.path)});
        if(id==='R006')check(badges[0].includes('接受')&&badges[1].includes('不接受'),'BOX accepted, nearest rejected');
        if(id==='R007')check(badges[0].includes('接受')&&(badges[1].includes('不接受')||badges[1].includes('不採用')),'native redraw remains rejected');
        if(id==='R004'&&variant.id==='raw')check(badges[1].includes('接受')&&!badges[0].includes('作者接受'),'raw B accepted only');
        if(id==='R009'){
          check(badges[0].includes('作者接受'),'accepted BOX or raw baseline stays accepted');
          if(variant.id==='1-BOX'){
            check(badges[1].includes('作者不接受'),'owner rejected repeat 1 BOX');
            const note=panels[1].querySelector('.asset-note').textContent;
            check(['頭髮','鞋子','手'].every(reason=>note.includes(reason)),'exact owner reasons visible');
          }else check(badges[1].includes('作者尚未驗收'),'raws and repeat 2 BOX remain unreviewed');
        }
        if(id==='R008')check(badges[1].includes('執行無效')&&!badges[1].includes('作者不接受'),'invalid protocol is separate from art rejection');
        if(id==='R013'){
          const preferred=variant.id==='2-BOX';
          check(badges[0].includes('作者尚未驗收'),'original-source output remains unreviewed');
          check(preferred?badges[1].includes('作者較偏好')&&badges[1].includes('尚未確認接受'):badges[1].includes('作者尚未驗收'),'only B02 BOX has relative preference, never full acceptance');
          check(panels[0].querySelector('h2').textContent.startsWith('比較圖1｜')&&panels[1].querySelector('h2').textContent.startsWith('比較圖2｜'),'ordinal labels survive vertical or horizontal layout');
        }
        if(id==='R010')check(badges.every(b=>b.includes('來源參照')),'diagnostic crops are references, not new owner art verdicts');
        if(/^R0(?:14|15|16|17|18|19|20)$/.test(id)){
          check(badges.every(b=>b.includes('作者尚未驗收')),'sweep variants cannot inherit source art acceptance or preference');
          check(panels.every((p,i)=>p.querySelector('h2').textContent.startsWith('比較圖'+(i+1)+'｜')),'stable image ordinal in every sweep pair');
          if(id==='R017'&&variant.id.endsWith('LINEAR_FLOAT'))check(app.displayed[0].path.includes('/SRGB_FLOAT/')&&app.displayed[1].path.includes('/LINEAR_FLOAT/'),'matched precision color-space control');
        }
      }
    }
    const paths=new Set();for(const c of app.catalog.cases){const arrays=[c.panels,...c.choices.map(v=>v.panels)];for(const group of arrays)for(const a of group){paths.add(a.path);for(const v of Object.values(a.stages||{}))paths.add(v);for(const v of Object.values(a.links||{}))paths.add(v);}for(const v of Object.values(c.links||{}))paths.add(v);}
    for(const p of paths)check((await fetch(p)).ok,'local link exists: '+p);
    return {variants:results,localLinks:paths.size};
  });
  if(report.baseline.catalogCount>=11){
    report.crops=await evaluate(page,async()=>{
      const app=window.spriteReviewApp;await app.selectCase('R010');await app.update({variant:'empty-hand-final',zoom:12,guides:false});
      const canvases=[...document.querySelectorAll('#comparison canvas')];
      const sizes=canvases.map(c=>({native:[c.width,c.height],display:[c.getBoundingClientRect().width,c.getBoundingClientRect().height]}));
      const feedback=await app.feedbackReport();return {sizes,zoom:app.state.zoom,feedback,guidesDisabled:document.getElementById('guides').disabled};
    });
    assert.equal(report.crops.zoom,12);assert(report.crops.guidesDisabled);
    for(const c of report.crops.sizes){assert.notEqual(c.native[0],128);assert.equal(c.display[0],c.native[0]*12);assert.equal(c.display[1],c.native[1]*12);}
    assert(report.crops.feedback.includes('選擇倍率：12×'));assert(report.crops.feedback.includes('實際顯示：12×'));await screenshot(page,'R010-detail-desktop');
    report.rawCrops=await evaluate(page,async()=>{await spriteReviewApp.update({variant:'empty-hand-raw'});return [...document.querySelectorAll('#comparison canvas')].map(c=>({native:[c.width,c.height],display:[c.getBoundingClientRect().width,c.getBoundingClientRect().height]}));});
    for(const c of report.rawCrops){assert.equal(c.native[0],c.display[0]);assert.equal(c.native[1],c.display[1]);}
  }
  if(report.baseline.catalogCount>9){await evaluate(page,async()=>{await spriteReviewApp.selectCase('R009');});await screenshot(page,'R009-desktop');}
  await evaluate(page,async()=>{await spriteReviewApp.selectCase('R006');});await screenshot(page,'R006-desktop');
  report.redraw=await evaluate(page,async()=>{
    const app=window.spriteReviewApp,hash=async c=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',c.getContext('2d').getImageData(0,0,c.width,c.height).data))].join(','),stages=[];
    await app.selectCase('R007');await app.update({variant:'A02',guides:false});
    for(const stage of ['base','shading','final']){await app.update({stage});const cs=[...document.querySelectorAll('#comparison canvas')];stages.push({stage,left:await hash(cs[0]),right:await hash(cs[1]),paths:app.displayed.map(x=>x.path)});}
    await app.update({stage:'final',bg:'dark',guides:true});const cs=[...document.querySelectorAll('#comparison canvas')],guide=[...cs[0].getContext('2d').getImageData(64,116,1,1).data];
    return {stages,guide,hasTenLayers:document.querySelectorAll('#comparison .art-source-details a').length>=10};
  });
  assert(report.redraw.stages.every(s=>s.left===report.redraw.stages[0].left));assert.equal(new Set(report.redraw.stages.map(s=>s.right)).size,3);assert.deepEqual(report.redraw.guide.slice(0,3),[223,130,116]);assert(report.redraw.hasTenLayers);await screenshot(page,'R007-desktop');
  report.feedback=await evaluate(page,async()=>{
    const app=window.spriteReviewApp;await app.selectCase('R006');document.getElementById('feedback-text').value='BOX可以，最近鄰不行';const before=JSON.stringify(app.catalog);let copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async value=>{copied=value;}},configurable:true});document.getElementById('copy-feedback').click();for(let i=0;i<100&&!copied;i++)await new Promise(r=>setTimeout(r,20));
    if(!copied.includes('實驗：R006')||!copied.includes('BOX可以，最近鄰不行')||!copied.includes('SHA256'))throw Error('feedback missing actual comparison context');if(before!==JSON.stringify(app.catalog))throw Error('copy action mutated official status');
    await app.selectCase('baseline');await app.selectCase('R006');return {copiedContext:true,formalStatusUnchanged:true,draftRetained:document.getElementById('feedback-text').value==='BOX可以，最近鄰不行'};
  });assert(report.feedback.draftRetained);
  report.legacy=await evaluate(page,async()=>{
    const app=window.spriteReviewApp;await app.selectCase('R001');const p=app.legacy;if(p.playing)throw Error('legacy auto-played');const bounds=[0,90,180,320,385,450,545,655,745].map(t=>p.phaseAt(t,false));document.querySelector('#legacy-player button').click();await new Promise(r=>setTimeout(r,920));const stopped={selected:p.selected,playing:p.playing};await app.selectCase('baseline');return {total:p.total,bounds,stopped,hiddenPlayerPaused:!p.playing};
  });assert.equal(report.legacy.total,745);assert.deepEqual(report.legacy.bounds,[0,1,2,3,4,5,6,7,7]);assert.deepEqual(report.legacy.stopped,{selected:7,playing:false});
  await page.call('Emulation.setDeviceMetricsOverride',{width:390,height:1000,deviceScaleFactor:1,mobile:true});
  report.mobile=await evaluate(page,async()=>{await spriteReviewApp.update({zoom:4});document.getElementById('feedback-text').value='這張BOX可以';const feedback=await spriteReviewApp.feedbackReport();return {viewport:innerWidth,content:document.documentElement.scrollWidth,widths:[...document.querySelectorAll('#comparison canvas')].map(c=>c.getBoundingClientRect().width),scaleLabels:[...document.querySelectorAll('.actual-scale')].map(e=>e.textContent),navScroll:document.getElementById('case-nav').scrollWidth>document.getElementById('case-nav').clientWidth,feedback};});assert(report.mobile.content<=report.mobile.viewport+1);assert(report.mobile.widths.every(w=>w<=334));assert(report.mobile.scaleLabels.some(v=>v.includes('2×')));assert(report.mobile.feedback.includes('選擇倍率：4×'));assert(report.mobile.feedback.includes('實際顯示：2×'));assert(report.mobile.feedback.includes('實際顯示：原圖縮覽'));await screenshot(page,'baseline-mobile');
}finally{await page.close();}
const race=await openPage('http://127.0.0.1:8769/viewer/?race='+Date.now());
try{
  await ready(race);await race.call('Network.enable');await race.call('Network.setCacheDisabled',{cacheDisabled:true});await race.call('Network.emulateNetworkConditions',{offline:false,latency:300,downloadThroughput:2000000,uploadThroughput:2000000});
  report.feedbackRace=await evaluate(race,async()=>{
    const app=window.spriteReviewApp,pending=app.selectCase('R007'),disabled=document.getElementById('copy-feedback').disabled;let blocked=false;try{await app.feedbackReport();}catch(e){blocked=e.message.includes('尚未完成載入');}await pending;
    document.getElementById('feedback-text').value='這一版重畫不接受';const snapshot=app.feedbackReport(),switching=app.selectCase('R006'),copied=await snapshot;await switching;
    return {disabledWhileLoading:disabled,reportBlockedWhileLoading:blocked,snapshotKeptOriginalCase:copied.includes('實驗：R007')&&!copied.includes('實驗：R006'),snapshotKeptOriginalAsset:copied.includes('/R007/A02/final.png')&&!copied.includes('/NEAREST/'),snapshotKeptOriginalInput:copied.includes('這一版重畫不接受'),finalCase:app.state.id};
  });assert(Object.values(report.feedbackRace).filter(v=>typeof v==='boolean').every(Boolean));assert.equal(report.feedbackRace.finalCase,'R006');
}finally{await race.close();}
const deep=await openPage('http://127.0.0.1:8769/viewer/#experiment=R007&variant=A01&stage=base&zoom=4&bg=dark&guides=1');
try{await ready(deep);report.deepLink=await evaluate(deep,()=>({state:spriteReviewApp.state,paths:spriteReviewApp.displayed.map(a=>a.path)}));assert.equal(report.deepLink.state.id,'R007');assert.equal(report.deepLink.state.variant,'A01');assert.equal(report.deepLink.state.stage,'base');assert(report.deepLink.paths[1].includes('/A01/01-base.png'));}finally{await deep.close();}
fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({viewer:'PASS',cases:report.baseline.catalogCount,variants:report.cases.variants.length,localLinks:report.cases.localLinks,mobileOverflow:report.mobile.content>report.mobile.viewport,feedback:report.feedback,legacy:report.legacy.stopped}));
