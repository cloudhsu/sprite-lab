const host=document.getElementById('front-method-comparison'),data=await(await fetch('front-methods.json')).json();
const controls=document.createElement('div');controls.innerHTML='<label>重畫階段 <select id="method-stage"><option value="final">最後細節</option><option value="base">色塊起形</option><option value="shading">明暗色群</option></select></label><label>背景 <select id="method-bg"><option value="#eee9df">淺底</option><option value="#252b3a">深底</option></select></label><label>原生倍率 <select id="method-scale"><option value="1">1×</option><option value="2" selected>2×</option><option value="4">4×</option></select></label><label><input id="method-guides" type="checkbox" checked>名義地面／錨點</label>';
const status=document.createElement('p'),panels=document.createElement('div');panels.style.cssText='display:flex;gap:18px;flex-wrap:wrap';host.append(controls,status,panels);let revision=0;
async function render(){
  const token=++revision,stage=document.getElementById('method-stage').value,bg=document.getElementById('method-bg').value,scale=Math.max(1,Math.min(Number(document.getElementById('method-scale').value),Math.floor((Math.min(1100,innerWidth-36))/128))),rows=[];
  for(const method of data.methods){
    const image=new Image();await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=reject;image.src=method.stages[stage];});
    const article=document.createElement('article'),canvas=document.createElement('canvas');article.style.width=128*scale+'px';article.style.maxWidth='100%';article.style.overflowWrap='anywhere';canvas.width=128;canvas.height=128;canvas.style.width=128*scale+'px';canvas.style.height='auto';const c=canvas.getContext('2d');c.fillStyle=bg;c.fillRect(0,0,128,128);c.imageSmoothingEnabled=false;c.drawImage(image,0,0);
    if(document.getElementById('method-guides').checked){c.strokeStyle='#598b79';c.beginPath();c.moveTo(0,116.5);c.lineTo(128,116.5);c.stroke();c.fillStyle='#df8274';c.fillRect(63,114,3,5);}
    const label=document.createElement('p');label.style.maxWidth='500px';label.textContent=method.label+' · 128²／'+scale+'× · '+method.owner_label;
    const role=document.createElement('p');role.style.maxWidth='500px';role.textContent=method.role+(method.id==='REDRAW'?'':' 轉換組沒有原生繪製階段，切階段時保留同一張轉換稿。');
    const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent='來源、操作與保留圖層';details.append(summary);
    for(const [name,path]of Object.entries(method.links)){const a=document.createElement('a');a.href=path;a.textContent=name;a.target='_blank';a.style.marginRight='12px';details.append(a);}
    article.append(canvas,label,role,details);rows.push(article);
  }
  if(token!==revision)return;panels.replaceChildren(...rows);status.textContent='R006只比較BOX／最近鄰；R007另做空白畫布重畫，幾何與色群也重新設計。原B的比較偏好不自動接受這些新版本。';
}
for(const id of ['method-stage','method-bg','method-scale','method-guides'])document.getElementById(id).onchange=render;window.addEventListener('resize',render);await render();window.frontMethods={data,render};
