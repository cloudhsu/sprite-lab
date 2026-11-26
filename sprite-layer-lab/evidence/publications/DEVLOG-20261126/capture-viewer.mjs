import fs from 'node:fs';
import {openPage} from './cdp-page.mjs';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?capture='+Date.now()+'#version=R016-V002&direction=NW&frame=4&inspection=final');
try{
 await new Promise(r=>setTimeout(r,1200));await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
 const result=await call('Runtime.evaluate',{expression:`(async()=>{const c=document.getElementById('composite-xray-canvas');for(let i=0;i<200;i++){if(c.dataset.state==='ready'&&c.dataset.frame==='R016-V002-NW-F05')return {image:c.toDataURL('image/png'),frame:c.dataset.frame,opacity:c.dataset.opacity,layers:c.dataset.layers};await new Promise(r=>setTimeout(r,25));}throw Error('Xray capture not ready');})()`,awaitPromise:true,returnByValue:true});
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));const data=result.result.value;fs.writeFileSync('evidence/publications/DEVLOG-20261126/assets/xray-NW-F05.png',Buffer.from(data.image.split(',')[1],'base64'));delete data.image;fs.writeFileSync('evidence/publications/DEVLOG-20261126/viewer-capture.json',JSON.stringify({kind:'REAL_VIEWER_CANVAS_CAPTURE',...data},null,2));
 const bounds=await call('Runtime.evaluate',{expression:`(()=>{const element=document.getElementById('animation-stage'),r=element.getBoundingClientRect();return {x:r.x,y:r.y+scrollY,width:r.width,height:r.height,scale:2};})()`,returnByValue:true});
 const capture=await call('Page.captureScreenshot',{format:'png',clip:bounds.result.value,captureBeyondViewport:true});fs.writeFileSync('evidence/publications/DEVLOG-20261126/assets/ground-NW-F05.png',Buffer.from(capture.data,'base64'));console.log(JSON.stringify(data));
}finally{await close();}
