import {openPage} from '../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..');
const output=process.argv[2];
if(!output||fs.existsSync(output))throw Error('Supply a new receipt path');
const reports=[];
for(const [lab,total,published,number] of [['layer',56,10,11],['pose',17,3,1]]){
 const file=path.join(root,`sprite-${lab}-lab/devlogs/index.html`);
 const page=await openPage(pathToFileURL(file).href);
 try{
  const evaluate=async expression=>{
   const value=await page.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
   if(value.exceptionDetails)throw Error(JSON.stringify(value.exceptionDetails));
   return value.result.value;
  };
  const report=await evaluate(`(async()=>{
   const topics=[...document.querySelectorAll('.topic')];
   const ids=[...document.querySelectorAll('[id]')].map(x=>x.id);
   const headings=topics.every(t=>t.querySelector('summary').textContent.startsWith(stories.find(s=>s.number===Number(t.dataset.number)).heading));
   const expected=stories.find(s=>s.number===${number});
   const matches=expected.heading===expected.facebook.split('\\n')[0]&&expected.threads[0].split('\\n')[0]==='1/3 '+expected.heading;
   const search=document.getElementById('search');search.value=expected.heading;search.dispatchEvent(new Event('input'));
   const found=topics.filter(t=>!t.hidden).map(t=>Number(t.dataset.number));
   search.value='';search.dispatchEvent(new Event('input'));
   Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.__capturedCopy=text;}},configurable:true});
   document.querySelector('[data-copy="${number}-fb"]').click();await new Promise(r=>setTimeout(r,25));
   const facebook=window.__capturedCopy===expected.facebook;
   document.querySelector('[data-copy="${number}-thread-0"]').click();await new Promise(r=>setTimeout(r,25));
   const threads=window.__capturedCopy===expected.threads[0];
   const image=document.querySelector('.gallery img');image.loading='eager';
   await Promise.race([image.decode(),new Promise((_,reject)=>setTimeout(()=>reject(Error('Image decode timeout')),5000))]);
   return {topics:topics.length,published:stories.filter(s=>s.status==='published').length,
    headings_match:headings,example_heading:expected.heading,copy_headings_match:matches,
    search_result:found,facebook_copy_matches:facebook,threads_copy_matches:threads,
    unique_dom_ids:ids.length===new Set(ids).size,first_image_size:[image.naturalWidth,image.naturalHeight],
    links:[...document.querySelectorAll('a[href],img[src]')].map(x=>x.href||x.src)};
  })()`);
  const missing=report.links.filter(url=>url.startsWith('file:')&&!fs.existsSync(fileURLToPath(url)));
  report.checked_local_links=report.links.length;delete report.links;
  if(report.topics!==total||report.published!==published||!report.headings_match||!report.copy_headings_match||
     !report.facebook_copy_matches||!report.threads_copy_matches||!report.unique_dom_ids||
     JSON.stringify(report.search_result)!==JSON.stringify([number])||missing.length||report.first_image_size[0]!==1080)
   throw Error(JSON.stringify({lab,report,missing}));
  reports.push({lab,status:'PASS',reader_sha256:createHash('sha256').update(fs.readFileSync(file)).digest('hex'),...report});
 }finally{await page.close();}
}
const receipt={id:'DEVLOG-NUMBERED-HEADINGS-BROWSER-A01',observed_at_utc:new Date().toISOString(),
 owned_fresh_tabs:true,system_clipboard_accessed:false,method:'navigator.clipboard stub inside owned page',reports};
fs.writeFileSync(output,JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(receipt));
