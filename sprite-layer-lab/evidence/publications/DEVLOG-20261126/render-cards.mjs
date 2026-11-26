import fs from 'node:fs';import path from 'node:path';
import {openPage} from './cdp-page.mjs';
const base='evidence/publications/DEVLOG-20261126',stories=JSON.parse(fs.readFileSync(base+'/stories.json','utf8')).stories,out=path.resolve(fs.readFileSync(base+'/output-path.txt','utf8').trim());
const args=process.argv.slice(2),selected=args.length?stories.filter(s=>args.includes(String(s.number))):stories;
const {call,close}=await openPage('http://127.0.0.1:8765/'+base+'/render.html?run='+Date.now());
const report=[];
try{
 await new Promise(r=>setTimeout(r,900));await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});
 for(const story of selected){
  for(let page=1;page<=6;page++){
   const response=await call('Runtime.evaluate',{expression:`window.renderSocialCard(${story.number},${page})`,awaitPromise:true,returnByValue:true});if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));const row=response.result.value;
   if(row.overflow)throw Error('Overflow '+JSON.stringify(row));
   const shot=await call('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1080,height:1350,scale:1},captureBeyondViewport:true});
   const name=String(page).padStart(2,'0')+'_'+['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得'][page-1]+'.png',target=path.join(out,story.folder,name);fs.writeFileSync(target,Buffer.from(shot.data,'base64'));row.file=target;report.push(row);
  }
  console.log('RENDERED '+story.number+' '+story.title);
 }
 const filename=base+'/render-report'+(args.length?'-'+args.join('-'):'')+'.json';fs.writeFileSync(filename,JSON.stringify({status:'PASS',cards:report},null,2));
}catch(error){fs.writeFileSync(base+'/render-failure-'+Date.now()+'.json',JSON.stringify({status:'FAIL',error:String(error),cardsCompleted:report},null,2));throw error;}finally{await close();}
