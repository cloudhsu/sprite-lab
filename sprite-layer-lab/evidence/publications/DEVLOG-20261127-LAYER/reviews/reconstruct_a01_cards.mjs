import fs from 'node:fs';import path from 'node:path';
import {openPage} from '../../DEVLOG-20261126/cdp-page.mjs';
const base='evidence/publications/DEVLOG-20261127-LAYER',original=JSON.parse(fs.readFileSync(base+'/render-report.json','utf8')),rows=[];
const {call,close}=await openPage('http://127.0.0.1:8765/'+base+'/render.html?review=A01');
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});
 for(const number of [24,25,26,27])for(let page=1;page<=6;page++){
  const result=await call('Runtime.evaluate',{expression:`window.renderSocialCard(${number},${page})`,awaitPromise:true,returnByValue:true});if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));const row=result.result.value;
  const previous=original.cards.find(c=>c.number===number&&c.page===page);if(row.text!==previous.text||row.overflow)throw Error('Original render text mismatch '+number+'/'+page);
  const shot=await call('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1080,height:1350,scale:1},captureBeyondViewport:true});const file=path.join(base,'history/reconstructed-A01','L'+number,String(page).padStart(2,'0')+'.png');fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,Buffer.from(shot.data,'base64'));rows.push({number,page,file,render_text_equal_original:true});
 }
 fs.writeFileSync(base+'/history/reconstructed-A01/manifest.json',JSON.stringify({status:'RENDERED_RECONSTRUCTION_NOT_ORIGINAL_PNG_BYTES',basis:'Exact recovered A01 input hash and original render text match. Initial affected PNGs had been overwritten before snapshot; no claim of original raster-byte recovery.',cards:rows},null,2)+'\n');
 console.log(JSON.stringify({reconstructed:rows.length,original_render_text_matches:true,original_PNG_byte_identity:'NOT_CLAIMED'}));
}finally{await close();}
