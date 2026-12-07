import fs from 'node:fs';
const out=process.argv[2];if(fs.existsSync(out))throw Error('PreserveQA');
const pages=await(await fetch('http://127.0.0.1:9228/json/list')).json(),page=pages.find(x=>x.type==='page');const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
let id=1;const pending=new Map();ws.addEventListener('message',e=>{const v=JSON.parse(e.data),item=pending.get(v.id);if(item){pending.delete(v.id);v.error?item.j(Error(JSON.stringify(v.error))):item.r(v.result);}});
const call=(method,params={})=>new Promise((r,j)=>{const n=id++;pending.set(n,{r,j});ws.send(JSON.stringify({id:n,method,params}));});
const evaluate=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(JSON.stringify(v.exceptionDetails));return v.result.value;};const result={};
try{
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1050,deviceScaleFactor:1,mobile:false});
 result.docs=await evaluate(`(async()=>{const assert=(x,m)=>{if(!x)throw Error(m);};document.querySelector('[data-lab-view="workflow"]').click();for(let i=0;i<150&&!document.getElementById('method-R014-statistics');i++)await new Promise(r=>setTimeout(r,20));
 const sections=[...document.querySelectorAll('[id^="method-R014"]')];assert(sections.length===3,'MissingR014sections');assert(document.getElementById('method-R014').querySelector('svg.flowchart'),'MissingR014flowchart');let links=0;
 for(const section of sections)for(const a of section.querySelectorAll('a[href]')){if(a.hash&&a.origin===location.origin&&a.pathname===location.pathname)continue;const r=await fetch(a.href);assert(r.ok,'BrokenR014doc '+a.href);links++;}
 document.getElementById('method-R014').scrollIntoView();return{R014sections:sections.length,relativeLinksChecked:links,flowcharts:document.querySelectorAll('svg.flowchart').length};})()`);
 const screenshot=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(out.replace('.json','.png'),Buffer.from(screenshot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});result.mobileNoOverflow=await evaluate('document.documentElement.scrollWidth<=innerWidth+1');if(!result.mobileNoOverflow)throw Error('Docsoverflow');
 result.latestSources=await evaluate(`(async()=>{const cat=await(await fetch('catalog.json',{cache:'no-store'})).json(),entry=cat.versions.find(v=>v.id==='R014-V007'),links=new Set();for(const frame of entry.directions.NW.frames)for(const item of frame.sources)links.add(new URL(item.path,location.href).href);for(const url of links){const response=await fetch(url);if(!response.ok)throw Error('Latestsource404 '+url);}return{uniqueLinksChecked:links.size,F06AdoptedGuidePresent:entry.directions.NW.frames[5].sources.some(v=>v.label.includes('BODY hold'))};})()`);
 result.status='PASS';fs.writeFileSync(out,JSON.stringify(result,null,2));process.stdout.write(JSON.stringify(result));
}catch(error){result.status='FAIL';result.error=String(error);fs.writeFileSync(out,JSON.stringify(result,null,2));throw error;}finally{ws.close();}
