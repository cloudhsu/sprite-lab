import fs from 'node:fs';import assert from 'node:assert/strict';
import {openPage} from '../../publications/DEVLOG-20261126/cdp-page.mjs';
const base='sprite-layer-lab/evidence/experiments/R051';const {call,close}=await openPage('http://127.0.0.1:8765/viewer/?qa=ground-before-'+Date.now()+'#version=R050-POLICY&direction=NW&frame=0&inspection=final');
try{
 await call('Network.setCacheDisabled',{cacheDisabled:true});await call('Page.reload',{ignoreCache:true});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
 const report=await evaluate('('+async function(){
  const pause=ms=>new Promise(r=>setTimeout(r,ms)),check=(v,m)=>{if(!v)throw Error(m)};for(let i=0;i<300&&(typeof state==='undefined'||state.version!=='R050-POLICY');i++)await pause(30);
  check(updateMotionReference.toString().includes('rootMotionOwner'),'AD001loaded');const v=currentVersion(),real=frames()[0],other=frames()[1],first={...real,motion_reference:{...real.motion_reference,ground_y:960}},current={...other,motion_reference:{...other.motion_reference,ground_y:940}};
  const toggle=document.getElementById('show-ground-reference');toggle.checked=true;toggle.dispatchEvent(new Event('change'));
  await updateMotionReference(v,current,first);const line=()=>document.querySelector('svg.motion-reference-overlay line'),lineY=line()?Number(line().getAttribute('y1')):null;
  check(lineY===960,'expectedpre-fixfirst-groundborrow');const missing={...other};delete missing.motion_reference;await updateMotionReference(v,missing,first);const missingY=line()?Number(line().getAttribute('y1')):null;check(missingY===960,'expectedpre-fixmissingborrow');await updateMotionReference(v,real,real);
  return {status:'BEFORE_FIX_TWO_SYNTHETIC_DEFECTS_REPRODUCED',loaded_script:document.querySelector('script[src*="motion-reference.js"]').src,cases:[{case:'Bothdeclarationsvalid,butcurrenty940vsbase960',expected_current_ground_y:940,observed_line_y:lineY,defect:'Lineusesfirstgroundwhilelabelclaims current'},{case:'Currentno declarationandnocamera, basehasdeclaration',expected_line_y:null,observed_line_y:missingY,defect:'Borrowedbasegroundwithoutcurrentauthority'}],scope:'Synthetic metadata arguments to actualviewerreadside; originalframes/PNGs unchanged; cache disabledonlytoreproduce knownpre-fixsource'};
 }.toString()+')()');fs.writeFileSync(base+'/checks/ground-before-defects.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}finally{await close();}
