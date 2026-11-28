import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/amendments/WORKFLOW-DIAGRAM-20261128';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/workflows.html?qa=flowfix-'+Date.now()+'#method-R047');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  await document.fonts.ready;const check=(v,m)=>{if(!v)throw Error(m)},svgs=[...document.querySelectorAll('svg.flowchart')];check(svgs.length===60,'all60');const overflow=[];let nodes=0,edges=0;
  for(const svg of svgs){const rects=[...svg.querySelectorAll('rect[data-node-id]')],texts=[...svg.querySelectorAll('text')];nodes+=rects.length;edges+=svg.querySelectorAll('path.flow-edge').length;check(rects.length===texts.length,'textcount');
   rects.forEach((rect,i)=>{const b=texts[i].getBBox(),x=+rect.getAttribute('x'),y=+rect.getAttribute('y'),w=+rect.getAttribute('width'),h=+rect.getAttribute('height');if(b.x<x+4||b.x+b.width>x+w-4||b.y<y+2||b.y+b.height>y+h-2)overflow.push({method:svg.closest('.method-card').id,node:rect.dataset.nodeId,text:texts[i].textContent,rect:[x,y,w,h],text_bbox:[b.x,b.y,b.width,b.height]});});
  }
  const card=document.getElementById('method-R047'),svg=card.querySelector('svg.flowchart');check(svg.querySelectorAll('rect[data-node-id]').length===9,'R047nine');check(svg.querySelectorAll('path.flow-edge').length===8,'R047eight');check(card.textContent.includes('作者尚未驗收')&&!card.textContent.includes('作者與live感知未知'),'knownownerstatus');card.scrollIntoView();
  return {status:overflow.length?'TEXT_OVERFLOW':'PASS',charts:svgs.length,nodes,edges,overflow,R047_nodes:9,R047_edges:8,R047_current_wording:'AM001 applied, ownerNOT_REVIEWED',scope:'Actualbrowser SVGstructure andnativefont textboxes; sourceMarkdown andspriteRGBA unchanged'};
 }.toString()+')()');
 fs.writeFileSync(base+'/browser-structure.json',JSON.stringify(report,null,2)+'\n');fs.writeFileSync(base+'/R047-after-desktop.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));
 const actual=await evaluate('document.querySelector("#method-R047 svg.flowchart").outerHTML');fs.writeFileSync(base+'/R047-after.svg',actual);
 console.log(JSON.stringify(report));assert.equal(report.status,'PASS');
}catch(e){fs.writeFileSync(base+'/browser-failure-'+Date.now()+'.json',JSON.stringify({error:String(e)},null,2)+'\n');throw e;}finally{await close();}
