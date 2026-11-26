// Reuse the project's CDP request pattern, with a fresh owned tab per job.
// This avoids reload commands racing a target's renderer navigation.
async function connect(url){
 const ws=new WebSocket(url);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
 let id=1;const pending=new Map();ws.addEventListener('message',event=>{const v=JSON.parse(event.data),p=pending.get(v.id);if(p){pending.delete(v.id);v.error?p.reject(Error(p.method+': '+JSON.stringify(v.error))):p.resolve(v.result);}});
 return {ws,call:(method,params={})=>new Promise((resolve,reject)=>{const n=id++;pending.set(n,{resolve,reject,method});ws.send(JSON.stringify({id:n,method,params}));})};
}
export async function openPage(url){
 const info=await(await fetch('http://127.0.0.1:9228/json/version')).json();const browser=await connect(info.webSocketDebuggerUrl);
 const target=await browser.call('Target.createTarget',{url});let metadata;
 for(let i=0;i<100;i++){const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json();metadata=pages.find(p=>p.id===target.targetId);if(metadata)break;await new Promise(r=>setTimeout(r,20));}
 if(!metadata)throw Error('Owned page not found');const page=await connect(metadata.webSocketDebuggerUrl);
 return {call:page.call,close:async()=>{page.ws.close();await browser.call('Target.closeTarget',{targetId:target.targetId});browser.ws.close();}};
}
