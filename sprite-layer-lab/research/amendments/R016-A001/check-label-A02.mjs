import fs from 'node:fs';
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json();
const page=pages.find(p=>p.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let id=1;const pending=new Map();
ws.addEventListener('message',e=>{const v=JSON.parse(e.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.j(Error(JSON.stringify(v.error))):p.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
try{
 await call('Page.navigate',{url:'http://127.0.0.1:8765/viewer/#version=R016-V002&direction=NE&frame=2&inspection=final'});
 await call('Page.reload',{ignoreCache:true});
 await new Promise(r=>setTimeout(r,1200));
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 const result=await call('Runtime.evaluate',{expression:`(async()=>{const s=document.getElementById('version');await document.getElementById('final-image').decode();const actual={id:s.value,label:s.selectedOptions[0].textContent,frame:document.getElementById('frame-name').textContent};if(actual.id!=='R016-V002'||!actual.label.startsWith('R016-V002'))throw Error(JSON.stringify(actual));return actual;})()`,awaitPromise:true,returnByValue:true});
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));
 fs.writeFileSync('evidence/amendments/R016-A001/browser-label.json',JSON.stringify({status:'PASS',actual:result.result.value},null,2));
 const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});
 fs.writeFileSync('evidence/amendments/R016-A001/corrected-viewer.png',Buffer.from(shot.data,'base64'));
 console.log(JSON.stringify(result.result.value));
}finally{ws.close();}
