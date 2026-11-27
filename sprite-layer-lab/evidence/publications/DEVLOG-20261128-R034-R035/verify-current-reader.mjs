import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/publications/DEVLOG-20261128-R034-R035';
const {call,close}=await openPage('http://127.0.0.1:8765/viewer/workflows.html?qa=L043-'+Date.now()+'#method-L043-publication');
try{
 const r=await call('Runtime.evaluate',{returnByValue:true,expression:'({cards:document.querySelectorAll(".method-card").length,flow:!!document.querySelector("#method-L043-publication svg.flowchart")})'});
 assert(!r.exceptionDetails);assert.equal(r.result.value.cards,119);assert.equal(r.result.value.flow,true);
 fs.writeFileSync(base+'/checks/current-workflow-reader.json',JSON.stringify({status:'PASS',...r.result.value},null,2)+'\n');
 console.log(JSON.stringify({status:'PASS',...r.result.value}));
}finally{await close();}
