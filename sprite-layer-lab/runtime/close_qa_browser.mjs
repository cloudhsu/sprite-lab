// Close the root-owned isolated debug browser; keep the user HTTP server running.
const meta=await(await fetch('http://127.0.0.1:9228/json/version',{signal:AbortSignal.timeout(3000)})).json();
const ws=new WebSocket(meta.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
ws.send(JSON.stringify({id:1,method:'Browser.close'}));await new Promise(r=>{ws.addEventListener('close',r,{once:true});setTimeout(r,2000);});ws.close();
process.stdout.write('Closed owned QA browser; local HTTP viewer left running.');
