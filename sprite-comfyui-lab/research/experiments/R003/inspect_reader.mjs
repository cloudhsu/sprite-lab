import fs from 'node:fs';
import {openPage} from '../../../../sprite-layer-lab/research/publications/DEVLOG-20261126/cdp-page.mjs';
const p=await openPage('http://127.0.0.1:8770/devlogs/');
try{const r=await p.call('Runtime.evaluate',{expression:'({text:document.body.innerText,buttons:[...document.querySelectorAll("button")].map(x=>x.textContent),images:document.querySelectorAll("img").length})',returnByValue:true});fs.writeFileSync('sprite-comfyui-lab/research/experiments/R003/checks/reader-dom-A02.json',JSON.stringify(r.result.value,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(r.result.value));}finally{await p.close();}
