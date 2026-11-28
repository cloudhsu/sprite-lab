import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/amendments/WORKFLOW-DIAGRAM-20261128';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/workflows.html?qa=flowcapture-'+Date.now()+'#method-R047');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const r=await call('Runtime.evaluate',{expression:'(async()=>{await document.fonts.ready;const svg=document.querySelector("#method-R047 svg.flowchart");svg.scrollIntoView({block:"center"});return {nodes:svg.querySelectorAll("rect[data-node-id]").length,edges:svg.querySelectorAll("path.flow-edge").length};})()',awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails);assert.deepEqual(r.result.value,{nodes:9,edges:8});
 fs.writeFileSync(base+'/R047-after-diagram.png',Buffer.from((await call('Page.captureScreenshot',{format:'png'})).data,'base64'));console.log('CAPTURED_ACTUAL_R047_NINE_NODE_EIGHT_EDGE_DIAGRAM');
}finally{await close();}
