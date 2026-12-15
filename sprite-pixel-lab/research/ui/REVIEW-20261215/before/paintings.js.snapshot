const $=id=>document.getElementById(id),data=await(await fetch('paintings.json')).json();let version=0;
const load=path=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=reject;im.src=path;});
async function render(){
  const own=++version,present=[];
  for(const study of data.studies){
    const variant=$('paint-revision').value==='latest'?study.variants.at(-1):study.variants.find(v=>v.id===$('paint-revision').value),stage=variant.stages.find(s=>s.label===$('paint-stage').value);
    const image=await load(stage.path),article=document.createElement('article'),canvas=document.createElement('canvas');canvas.width=128;canvas.height=128;
    const scale=Math.max(1,Math.min(Number($('paint-scale').value),Math.floor((Math.min(1100,innerWidth-36))/128)));
    canvas.style.width=(128*scale)+'px';canvas.style.height='auto';const context=canvas.getContext('2d');context.fillStyle=$('paint-bg').value;context.fillRect(0,0,128,128);context.imageSmoothingEnabled=false;context.drawImage(image,0,0);
    const caption=document.createElement('p');caption.textContent=`${study.label} ${variant.id} · 身高${variant.height_px}px · ${variant.operations}操作 · 顯示${scale}× · ${study.id==='R003'?'最新Q版造型已被作者否決，歷史稿保留':'作者尚未驗收'}`;
    const source=document.createElement('a');source.href=variant.source;source.textContent='可編輯繪圖指令';source.target='_blank';
    const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent=variant.layers.length+'個保留圖層';details.append(summary);
    for(const layer of variant.layers){const a=document.createElement('a');a.href=layer.path;a.textContent=layer.id;a.style.marginRight='12px';a.target='_blank';details.append(a);}
    article.append(canvas,caption,source,details);present.push(article);
  }
  if(own!==version)return;$('paint-panels').replaceChildren(...present);$('paint-status').textContent='一般版作者尚未驗收；最新Q版造型已被作者否決。程式與AI檢查不能代替美術接受。';
}
for(const id of ['paint-revision','paint-stage','paint-bg','paint-scale'])$(id).addEventListener('change',render);window.addEventListener('resize',render);
await render();window.nativePaintings={data,render};
