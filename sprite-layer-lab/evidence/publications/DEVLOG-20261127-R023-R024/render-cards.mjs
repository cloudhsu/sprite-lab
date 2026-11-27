import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';
const base='evidence/publications/DEVLOG-20261127-R023-R024',data=JSON.parse(fs.readFileSync(base+'/stories.json','utf8'));
const args=process.argv.slice(2),selected=args.length?data.stories.filter(s=>args.includes(String(s.number))):data.stories;
if(selected.length!==(args.length||1))throw Error('Unknown story');
const run=Date.now(),{call,close}=await openPage('http://127.0.0.1:8765/'+base+'/render.html?run='+run);const report=[],backups=[];
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});
 for(const story of selected){
  const destination=path.resolve(story.folder);if(!destination.startsWith(path.resolve('devlogs')+path.sep))throw Error('Invalid destination');
  fs.mkdirSync(destination,{recursive:true});
  for(let page=1;page<=6;page++){
   const result=await call('Runtime.evaluate',{expression:`window.renderSocialCard(${story.number},${page})`,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));const row=result.result.value;
   if(row.overflow)throw Error('Overflow '+story.number+'/'+page+' '+JSON.stringify(row));
   const shot=await call('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1080,height:1350,scale:1},captureBeyondViewport:true});
   const file=path.join(destination,String(page).padStart(2,'0')+'_'+['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'][page-1]+'.png');
   if(fs.existsSync(file)){const bytes=fs.readFileSync(file),backup=path.join(base,'history','before-render-'+run,story.post_id,path.basename(file));fs.mkdirSync(path.dirname(backup),{recursive:true});fs.writeFileSync(backup,bytes);backups.push({file:path.relative(process.cwd(),file).replaceAll(path.sep,'/'),preserved_at:backup.replaceAll(path.sep,'/'),sha256:crypto.createHash('sha256').update(bytes).digest('hex')});fs.writeFileSync(base+'/history/before-render-'+run+'/manifest.json',JSON.stringify({status:'EXACT_PREVIOUS_BYTES_RETAINED',files:backups},null,2)+'\n');}
   fs.writeFileSync(file,Buffer.from(shot.data,'base64'));row.file=path.relative(process.cwd(),file).replaceAll(path.sep,'/');report.push(row);
  }
  console.log('RENDERED L'+story.number+' '+story.title);
 }
 fs.writeFileSync(base+'/render-report-'+run+(args.length?'-'+args.join('-'):'')+'.json',JSON.stringify({status:'PASS',cards:report},null,2)+'\n');
}catch(error){fs.writeFileSync(base+'/render-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error),cardsCompleted:report},null,2)+'\n');throw error;}finally{await close();}
