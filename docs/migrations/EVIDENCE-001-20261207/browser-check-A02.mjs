// Fresh owned tabs only; local HTTP and intercepted copy handler, no social writes.
import {openPage} from '../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
const root=process.cwd(),base=new URL('.',import.meta.url),results=[];
function check(x,m){if(!x)throw Error(m);}
async function evaluate(p,expression){const r=await p.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
let page;
try{
 const inventory=JSON.parse(await fs.readFile(new URL('before.json',base),'utf8'));
 for(const [lab,kind,port]of [['sprite-layer-lab','layer',8765],['sprite-pose-lab','pose',8767]]){
  const row=inventory.files.find(r=>r.old.startsWith(lab+'/evidence/experiments/R001/attempts/')&&r.old.endsWith('/raw.png'));
  check(row,'R001 raw missing');const suffix=row.old.split('/evidence/')[1];const response=await fetch(`http://127.0.0.1:${port}/evidence/${suffix}`);check(response.status===200,'legacy HTTP raw');
  const digest=crypto.createHash('sha256').update(Buffer.from(await response.arrayBuffer())).digest('hex');check(digest===row.sha256,'wrong Lab raw');
  const sibling=kind==='layer'?'pose':'layer';check((await fetch(`http://127.0.0.1:${port}/evidence/${sibling}/${suffix}`)).status===403,'cross Lab route');results.push({case:'lab-isolated-legacy-raw',lab,sha256:digest});
 }
 page=await openPage('http://127.0.0.1:8767/viewer/#action=hurt&version=ATLAS-HURT-P038&direction=E&frame=F01');
 const playback=await evaluate(page,`(async()=>{for(let i=0;i<100;i++){if(typeof data!=='undefined'&&data&&$('raw').naturalWidth)break;await new Promise(r=>setTimeout(r,30));}await play();for(let i=0;i<100&&playing;i++)await new Promise(r=>setTimeout(r,30));return{frame:$('frame').value,state:$('play-state').textContent,ended:trace.some(x=>x.state==='ENDED'),directions:Object.keys(version().directions).length};})()`);
 check(playback.frame==='F04'&&playback.ended&&playback.directions===8,'Hurt once contract');results.push({case:'hurt-playback',...playback});await page.close();page=null;
 page=await openPage('http://127.0.0.1:8767/viewer/#action=move&version=ATLAS-MOVE-P039&direction=E&frame=F01');
 const pair=await evaluate(page,`(async()=>{for(let i=0;i<100;i++){if(typeof data!=='undefined'&&data&&$('raw').naturalWidth)break;await new Promise(r=>setTimeout(r,30));}return{sources:[...$('source-atlases').querySelectorAll('a')].map(a=>a.href),guide:sequence().frames[0].guide,notes:$('metrics').textContent,selected:production.clips.find(c=>c.action==='move'&&c.direction==='E').selected_version};})()`);
 check(pair.sources.length===2&&pair.guide.includes('/inspection/move/E/A02/')&&pair.selected==='ATLAS-MOVE-P023'&&pair.notes.includes('作者尚未驗收'),'R039 source/reference/QA');
 for(const url of pair.sources)check((await fetch(url)).status===200,'borrowed raw unavailable');results.push({case:'borrowed-pair-and-A02',...pair});await page.close();page=null;
 page=await openPage('http://127.0.0.1:8767/devlogs/index.html');
 const posts=await evaluate(page,`(async()=>{const topics=[...document.querySelectorAll('.topic')],checked=[];let copied=null;Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>copied=text}});for(let n=13;n<=17;n++){const topic=topics.find(t=>Number(t.dataset.number)===n);if(!topic)throw Error('New post missing');topic.open=true;const images=[...topic.querySelectorAll('img')];images.forEach(i=>i.loading='eager');await Promise.race([Promise.all(images.map(i=>i.decode())),new Promise((_,reject)=>setTimeout(()=>reject(Error('decode timeout')),10000))]);const story=stories.find(s=>s.number===n);topic.querySelector('[data-copy="'+n+'-fb"]').click();await new Promise(r=>setTimeout(r,20));if(copied!==story.facebook)throw Error('copy mismatch');checked.push({number:n,images:images.length,sizes:images.map(i=>[i.naturalWidth,i.naturalHeight]),draft:topic.querySelector('.status').textContent});}const search=document.getElementById('search');search.value='借用前四格';search.dispatchEvent(new Event('input'));return{topics:topics.length,checked,visible:topics.filter(t=>!t.hidden).map(t=>Number(t.dataset.number))};})()`);
 check(posts.topics===17&&posts.visible.length===1&&posts.visible[0]===17,'single reader/search');check(posts.checked.every(x=>x.images===6&&x.sizes.every(s=>s[0]===1080&&s[1]===1350)&&x.draft.includes('草稿')),'new post images/status');results.push({case:'five-new-drafts',...posts});
 const shot=await page.call('Page.captureScreenshot',{format:'png'});await fs.writeFile(new URL('pose-reader-A02.png',base),Buffer.from(shot.data,'base64'));
 const manifest=JSON.parse(await fs.readFile(path.join(root,'sprite-pose-lab/devlogs/manifest.json'),'utf8'));let served=0;for(const story of manifest.stories.filter(s=>s.number>=13)){for(const image of story.images){const uri='http://127.0.0.1:8767/devlogs/'+encodeURIComponent(story.folder)+'/'+encodeURIComponent(image.file);const response=await fetch(uri);check(response.status===200,'new card HTTP');const digest=crypto.createHash('sha256').update(Buffer.from(await response.arrayBuffer())).digest('hex');check(digest===image.sha256,'new card SHA');served++;}}check(served===30,'new cards count');results.push({case:'latest-thirty-served-card-bytes',files:served});
 const progress=await(await fetch('http://127.0.0.1:8765/viewer/progress.json')).json();check(progress.warnings.length===0,'stage warnings after migration');results.push({case:'layer-stage',runs:progress.runs.length,warnings:0});
 await fs.writeFile(new URL('browser-check-A02.json',base),JSON.stringify({status:'PASS',results,real_clipboard_writes:0,subjective_art_acceptance:'NOT_EVALUATED'},null,2)+'\n');console.log(JSON.stringify({status:'PASS',cases:results.length}));
}finally{if(page)await page.close();}
