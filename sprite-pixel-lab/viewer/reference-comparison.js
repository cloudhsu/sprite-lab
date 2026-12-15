const host=document.getElementById('reference-trial'),data=await(await fetch('reference-trial.json')).json();
let serial=0;
const controls=document.createElement('div');
controls.innerHTML='<label>階段 <select id="ref-stage"><option value="protected">R005 保留藍色色位（純轉換）</option><option value="retouched">R004 局部修繪後</option><option value="converted">R004 共同規則轉換後</option><option value="raw">模型原參照</option></select></label><label>背景 <select id="ref-bg"><option value="#eee9df">淺底</option><option value="#252b3a">深底</option></select></label><label>原生圖倍率 <select id="ref-scale"><option value="1">1×</option><option value="2">2×</option><option value="4" selected>4×</option></select></label>';
const status=document.createElement('p'),panels=document.createElement('div');panels.style.cssText='display:flex;gap:18px;flex-wrap:wrap';
host.append(controls,status,panels);
async function render(){
  const token=++serial,stage=document.getElementById('ref-stage').value,bg=document.getElementById('ref-bg').value;
  const scale=Math.max(1,Math.min(Number(document.getElementById('ref-scale').value),Math.floor((Math.min(1100,innerWidth-36))/128)));
  const rows=[];
  for(const arm of data.arms){
    const row=document.createElement('article'),img=new Image(),path=arm[stage]||arm.raw;
    await new Promise((resolve,reject)=>{img.onload=resolve;img.onerror=reject;img.src=path;});
    const canvas=document.createElement('canvas'),isRaw=stage==='raw'&&arm.id!=='control';
    canvas.width=isRaw?img.naturalWidth:128;canvas.height=isRaw?img.naturalHeight:128;
    canvas.style.width=(isRaw?Math.min(384,innerWidth-36):128*scale)+'px';canvas.style.height='auto';
    const c=canvas.getContext('2d');c.fillStyle=bg;c.fillRect(0,0,canvas.width,canvas.height);c.imageSmoothingEnabled=false;c.drawImage(img,0,0);
    const caption=document.createElement('p');caption.style.maxWidth='500px';caption.textContent=arm.label+' · '+(isRaw?'原始'+img.naturalWidth+'×'+img.naturalHeight+'縮覽，不代表邏輯網格':128+'×128原生圖 · '+scale+'×')+' · '+(isRaw?(arm.raw_review_label||arm.owner_label):arm.owner_label);
    const metrics=document.createElement('p');metrics.style.maxWidth='500px';metrics.textContent=arm.metrics;
    const links=document.createElement('p');for(const [name,url]of Object.entries(arm.links||{})){const a=document.createElement('a');a.href=url;a.target='_blank';a.textContent=name;a.style.marginRight='12px';links.append(a);}
    row.append(canvas,caption,metrics,links);rows.push(row);
  }
  if(token!==serial)return;panels.replaceChildren(...rows);status.textContent='R004：原參照→同規則轉換→局部修繪。R005：重用原圖，只改色盤，沒有再產圖或修繪。每組n=1，尚未製作四向動作。';
}
for(const id of ['ref-stage','ref-bg','ref-scale'])document.getElementById(id).onchange=render;window.addEventListener('resize',render);await render();window.referenceTrial={data,render};
