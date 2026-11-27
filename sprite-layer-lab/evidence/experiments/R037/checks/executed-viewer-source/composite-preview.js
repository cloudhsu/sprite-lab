'use strict';
(() => {
  const get=id=>document.getElementById(id);
  const image=get('final-image'),canvas=get('composite-xray-canvas');
  const slider=get('composite-opacity'),value=get('composite-opacity-value'),toggle=get('composite-xray');
  const note=get('composite-preview-note'),restore=get('composite-opaque');
  const recipes=new Map(),images=new Map();
  let current=null,revision=0;
  function localURL(path,base=location.href){
    const url=new URL(path,base);
    if(url.origin!==location.origin||!['http:','https:'].includes(url.protocol))throw Error('圖層來源必須位於本機實驗站');
    return url.href;
  }
  function cached(cache,key,create,limit){
    if(cache.has(key)){const result=cache.get(key);cache.delete(key);cache.set(key,result);return result;}
    const result=create();cache.set(key,result);
    if(cache.size>limit)cache.delete(cache.keys().next().value);
    result.catch(()=>{if(cache.get(key)===result)cache.delete(key);});
    return result;
  }
  function loadRecipe(frame){
    const url=localURL(frame.composition_record);
    return cached(recipes,url,async()=>{const response=await fetch(url);if(!response.ok)throw Error('無法讀取圖層配方');return response.json();},32);
  }
  function loadImage(url){
    return cached(images,url,async()=>{const part=new Image();part.src=url;await part.decode();return part;},24);
  }
  async function render(){
    const ticket=++revision,entry=current;
    const alpha=Number(slider.value)/100;
    value.value=Math.round(alpha*100)+'%';
    canvas.hidden=true;canvas.dataset.state='inactive';delete canvas.dataset.frame;
    const applicable=!!entry?.frame&&entry.isFinal&&!entry.isGuide;
    slider.disabled=toggle.disabled=restore.disabled=!applicable;
    image.hidden=!entry?.frame;image.style.opacity=applicable?String(alpha):'1';
    if(!applicable){note.textContent=entry?.frame?'導引與分層來源維持原樣顯示。':'選取合成圖後可調整透明度。';return;}
    if(alpha===1){note.textContent=entry.frame.diagnostic_only?'顯示 100% 診斷合成圖；尚未正式採用。':'顯示 100% 正式合成圖。';return;}
    if(!toggle.checked){note.textContent='合成圖半透明預覽；勾選透視圖層可看遮擋後的部件。';return;}
    if(!entry.frame.composition_record){note.textContent='此版本未提供圖層定位，先顯示半透明合成圖。';return;}
    note.textContent='載入透視圖層…';canvas.dataset.state='loading';
    try{
      const recipe=await loadRecipe(entry.frame);
      const layers=recipe.unscoped_source_layers||recipe.layers;
      if(!Array.isArray(recipe.canvas)||recipe.canvas.length!==2||!recipe.canvas.every(v=>Number.isInteger(v)&&v>0)||!Array.isArray(layers)||!layers.length)throw Error('沒有完整圖層定位');
      if(layers.some(layer=>!layer.source||!Array.isArray(layer.paste_xy)||layer.paste_xy.length!==2||!layer.paste_xy.every(Number.isInteger)||layer.id==='ORIGINAL-outside-repair'))throw Error('此版本只有局部修正圖層');
      const parts=await Promise.all(layers.map(layer=>loadImage(localURL('../'+layer.source))));
      if(ticket!==revision)return;
      const scratch=document.createElement('canvas');[scratch.width,scratch.height]=recipe.canvas;
      const context=scratch.getContext('2d');context.globalAlpha=alpha;
      parts.forEach((part,index)=>{const [x,y]=layers[index].paste_xy;context.drawImage(part,x,y);});
      canvas.width=scratch.width;canvas.height=scratch.height;
      canvas.getContext('2d').drawImage(scratch,0,0);
      canvas.hidden=false;image.hidden=true;
      canvas.dataset.state='ready';canvas.dataset.frame=recipe.id||entry.frame.id;canvas.dataset.opacity=String(alpha);canvas.dataset.layers=String(layers.length);
      note.textContent='各圖層以 '+value.value+' 不透明度疊合，可查看遮擋後的部件；原圖不變。';
    }catch(error){
      if(ticket!==revision)return;
      canvas.dataset.state='fallback';
      note.textContent='此格無法重建完整圖層，先顯示半透明合成圖。';
    }
  }
  window.updateCompositePreview=(frame,options)=>{current={frame,...options};render();};
  slider.addEventListener('input',render);
  toggle.addEventListener('change',render);
  restore.addEventListener('click',()=>{slider.value='100';render();});
})();
