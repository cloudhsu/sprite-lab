import fs from 'node:fs';
import {openPage} from '../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const page=await openPage('http://127.0.0.1:8188');
try{
 const r=await page.call('Runtime.evaluate',{expression:'('+async function(){
  await new Promise(r=>setTimeout(r,3000));
  return {title:document.title,ids:[...document.querySelectorAll('[id]')].slice(0,25).map(x=>({id:x.id,children:x.childElementCount})),
   text:document.body.innerText.slice(0,1200),html:document.body.innerHTML.slice(0,1000),canvases:document.querySelectorAll('canvas').length};
 }.toString()+')()',awaitPromise:true,returnByValue:true});
 const value=r.result.value;
 fs.writeFileSync('sprite-comfyui-lab/research/initialization/COMFY-INIT-20261217/checks/DOM-A01.json',JSON.stringify(value,null,2)+'\n',{flag:'wx'});
 console.log(JSON.stringify(value));
}finally{await page.close();}
