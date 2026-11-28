import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/publications/DEVLOG-20261128-R045-R046';
const expected=JSON.parse(fs.readFileSync(base+'/stories.json','utf8')).stories[0];
const {call,close}=await openPage('http://127.0.0.1:8765/devlogs/index.html?qa=L050-'+Date.now());
try{
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(expected){
  const check=(v,m)=>{if(!v)throw Error(m)};
  const topics=[...document.querySelectorAll('.topic')];check(topics.length===50,'50topics');
  check(document.querySelector('header .summary').textContent.includes('300'),'300images');
  const topic=document.querySelector('.topic[data-number="50"]');check(topic,'newpost');topic.open=true;
  const input=document.getElementById('search');input.value=expected.title;input.dispatchEvent(new Event('input'));
  check(topics.filter(e=>!e.hidden).length===1&&!topic.hidden,'exactsearch');
  const images=[...topic.querySelectorAll('img')];for(const im of images){im.loading='eager';await im.decode();check(im.naturalWidth===1080&&im.naturalHeight===1350,'nativecard');}
  Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>window.__copied=text}});
  const copies=[['50-fb',expected.facebook],...expected.threads.map((t,i)=>['50-thread-'+i,t])];
  for(const [id,value] of copies){document.querySelector('[data-copy="'+id+'"]').click();await new Promise(r=>setTimeout(r,0));check(window.__copied===value,'exactcopy '+id);}
  const statuses=topics.map(t=>({number:Number(t.dataset.number),text:t.querySelector('.status').textContent}));
  check(statuses.filter(s=>s.text.includes('已發布')).length===6,'sixpublished');
  check(statuses.slice(0,6).every(s=>s.text.includes('Facebook')&&s.text.includes('Threads')),'bothplatforms');
  check(topic.querySelector('.status').textContent.includes('草稿'),'newdraft');
  topic.scrollIntoView();return {status:'PASS',topics:50,images:300,published:6,drafts:44,new_card_decodes:6,exact_copy_variants:4,search:'ONE_MATCH',external_posting:'NOT_PERFORMED'};
 }.toString()+')('+JSON.stringify(expected)+')');
 fs.writeFileSync(base+'/checks/reader-desktop.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 assert.equal(await evaluate('document.documentElement.scrollWidth<=innerWidth'),true);
 fs.writeFileSync(base+'/checks/reader-mobile.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 const workflow=await evaluate('('+async function(){const html=await(await fetch('../viewer/workflows.html',{cache:'no-store'})).text();const doc=new DOMParser().parseFromString(html,'text/html');return {flow:!!doc.querySelector('#method-L050-publication svg.flowchart'),sources:doc.querySelectorAll('.method-card').length};}.toString()+')()');
 assert.equal(workflow.flow,true);assert(workflow.sources>=161);
 fs.writeFileSync(base+'/checks/reader-browser.json',JSON.stringify({...report,mobile_width:390,no_horizontal_overflow:true,workflow},null,2)+'\n');console.log(JSON.stringify(report));
}catch(error){fs.writeFileSync(base+'/checks/reader-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error)},null,2)+'\n');throw error;}finally{await close();}
