import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {openPage} from '../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';

const root=process.cwd(),registry=JSON.parse(fs.readFileSync('lab-registry.json','utf8')),results=[];
for(const lab of registry.labs){
 const {call,close}=await openPage(pathToFileURL(path.join(root,lab.devlog_web)).href);
 try{
  const r=await call('Runtime.evaluate',{expression:`(async()=>{await document.fonts.ready;const h=document.querySelector('h1')?.textContent;if(h!==${JSON.stringify(lab.theme)})throw Error('Wrong series heading '+h);return {heading:h,title:document.title};})()`,awaitPromise:true,returnByValue:true});
  if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));results.push({lab:lab.id,...r.result.value});
 }finally{await close();}
}
console.log(JSON.stringify({status:'PASS',scope:'Independent series headings',results}));
// Full layer image/copy QA: node tools/qa_layer_series.mjs <new receipt directory>.
