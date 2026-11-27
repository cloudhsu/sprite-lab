import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';
import {openPage} from './cdp-page.mjs';
const base='evidence/publications/DEVLOG-20261126',stories=JSON.parse(fs.readFileSync(base+'/stories.json','utf8')).stories,out=path.resolve(fs.readFileSync(base+'/output-path.txt','utf8').trim());
const args=process.argv.slice(2),pageArg=args.find(a=>a.startsWith('--page=')),numbers=args.filter(a=>!a.startsWith('--page=')),selected=numbers.length?stories.filter(s=>numbers.includes(String(s.number))):stories;
const pages=pageArg?[Number(pageArg.split('=')[1])]:[1,2,3,4,5,6];if(pages.some(p=>!Number.isInteger(p)||p<1||p>6)||selected.length!==(numbers.length||stories.length))throw Error('Invalid pages or story selection');
const {call,close}=await openPage('http://127.0.0.1:8765/'+base+'/render.html?run='+Date.now());
const report=[],run=Date.now(),backups=[];
try{
 await new Promise(r=>setTimeout(r,900));await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});
 for(const story of selected){
  const meta=JSON.parse(fs.readFileSync('evidence/publications/LAYER-SERIES/posts/L'+String(story.number).padStart(3,'0')+'/post.json','utf8'));
  const destination=path.resolve(meta.folder);if(!destination.startsWith(out+path.sep))throw Error('Invalid destination');
  for(const page of pages){
   const response=await call('Runtime.evaluate',{expression:`window.renderSocialCard(${story.number},${page})`,awaitPromise:true,returnByValue:true});if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));const row=response.result.value;
   if(row.overflow)throw Error('Overflow '+JSON.stringify(row));
   const shot=await call('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1080,height:1350,scale:1},captureBeyondViewport:true});
   const name=String(page).padStart(2,'0')+'_'+['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'][page-1]+'.png',target=path.join(destination,name);
   if(fs.existsSync(target)){const bytes=fs.readFileSync(target),backup=path.join(base,'history','before-render-'+run,meta.post_id,name);fs.mkdirSync(path.dirname(backup),{recursive:true});fs.writeFileSync(backup,bytes);backups.push({file:target,preserved_at:backup,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});fs.writeFileSync(base+'/history/before-render-'+run+'/manifest.json',JSON.stringify({status:'EXACT_PREVIOUS_BYTES_RETAINED',files:backups},null,2)+'\n');}
   fs.writeFileSync(target,Buffer.from(shot.data,'base64'));row.file=target;report.push(row);
  }
  console.log('RENDERED '+story.number+' '+story.title);
 }
 const filename=base+'/render-report-'+run+(pageArg?'-page-'+pages[0]+'-series-theme-v1':numbers.length?'-'+numbers.join('-'):'')+'.json';fs.writeFileSync(filename,JSON.stringify({status:'PASS',cards:report},null,2));
}catch(error){fs.writeFileSync(base+'/render-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error),cardsCompleted:report},null,2));throw error;}finally{await close();}
