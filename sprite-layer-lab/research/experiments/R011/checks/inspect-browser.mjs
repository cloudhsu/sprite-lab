import fs from 'node:fs';
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json();const page=pages.find(p=>p.type==='page');
const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));
ws.send(JSON.stringify({id:1,method:'Runtime.evaluate',params:{expression:`JSON.stringify({url:location.href,errors:window.__qaErrors,views:[...document.querySelectorAll('main')].map(e=>({id:e.id,hidden:e.hidden})),scripts:[...document.scripts].map(s=>s.src),body:document.body.textContent.slice(0,500),switcher:typeof setLabView})`,returnByValue:true}}));
const result=await new Promise(r=>ws.addEventListener('message',e=>{const v=JSON.parse(e.data);if(v.id===1)r(v);},{once:true}));
fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));ws.close();
