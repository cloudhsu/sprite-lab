import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/evidence/publications/DEVLOG-20261126/cdp-page.mjs';
const out=new URL('./browser-nav-A03.json',import.meta.url);
if(fs.existsSync(out))throw Error('Retain prior navigation QA');
const rows=[];
for(const [action,direction,expected]of [['atk01','N','ATLAS-V002'],['atk01','W','ATLAS-W-P011'],['idle','N',null]]){
 const {call,close}=await openPage('http://127.0.0.1:8767/viewer/?review=expand-nav#'+new URLSearchParams({action,direction}));
 try{
  const response=await call('Runtime.evaluate',{awaitPromise:true,returnByValue:true,expression:`(async()=>{
   for(let i=0;i<100&&!window.poseViewer;i++)await new Promise(r=>setTimeout(r,50));
   if(!window.poseViewer)throw Error('Viewer not initialized');
   const $=id=>document.getElementById(id);
   return {action:$('action').value,direction:$('direction').value,version:$('version').value,rawHidden:$('raw').hidden,playDisabled:$('play').disabled,scope:$('scope').textContent};
  })()`});
  if(response.exceptionDetails)throw Error(JSON.stringify(response.exceptionDetails));
  const row=response.result.value;
  if(row.action!==action||row.direction!==direction||row.version!==(expected||''))throw Error('Wrong direction/default version '+JSON.stringify(row));
  if(!expected&&(!row.rawHidden||!row.playDisabled||!row.scope.includes('呼吸變化')))throw Error('False idle art or missing breathing intent');
  rows.push(row);
 }finally{await close();}
}
fs.writeFileSync(out,JSON.stringify({status:'PASS_DIRECTION_DEFAULTS_AND_VISIBLE_BREATHING_REQUIREMENT',rows},null,2)+'\n');
console.log(JSON.stringify({status:'PASS_DIRECTION_DEFAULTS_AND_VISIBLE_BREATHING_REQUIREMENT',cases:rows.length}));
