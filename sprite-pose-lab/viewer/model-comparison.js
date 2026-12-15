// Static repeated candidates stay separate from the existing action timeline.
(()=>{'use strict';
 const anchor=document.getElementById('generation-timing');
 const section=document.createElement('details');section.id='model-comparison';section.hidden=true;
 section.innerHTML='<summary>R040｜GPT 2.6 單格模型比較（12 張首次草稿）</summary><p id="model-status"></p><div class="controls"><label>案例 <select id="model-case"></select></label><label>重複 <select id="model-take"><option value="1">第 1 次</option><option value="2">第 2 次</option><option value="3">第 3 次</option></select></label></div><p id="model-scope"></p><div class="panels" id="model-panels"></div><details><summary>本案例實際生成導引</summary><div class="scene" style="max-width:600px"><img id="model-guide" alt="R040 同案例兩模型共用的姿勢導引"></div><a id="model-guide-link" target="_blank">開啟原始導引</a></details><p><a id="model-result-link" target="_blank">本輪結果、分母與限制</a></p>';
 anchor.after(section);
 const get=id=>document.getElementById(id);
 fetch('model-comparison.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json();}).then(data=>{
   if(data.kind!=='STATIC_COMPARISON_NOT_ANIMATION')throw Error('Unexpected comparison schema');
   section.hidden=false;get('model-status').textContent=data.status;
   get('model-scope').textContent=data.limits+' 本輪不增加 64 段動畫的製作覆蓋。';
   get('model-result-link').href=data.source;
   for(const item of data.cases){const option=document.createElement('option');option.value=item.id;option.textContent=item.label;get('model-case').append(option);}
   const query=new URLSearchParams(location.search);
   if(data.cases.some(c=>c.id===query.get('case')))get('model-case').value=query.get('case');
   if(['1','2','3'].includes(query.get('take')))get('model-take').value=query.get('take');
   function render(){
     const c=data.cases.find(c=>c.id===get('model-case').value),take=Number(get('model-take').value);
     const guide=get('model-guide');guide.src=c.guide;get('model-guide-link').href=c.guide;
     const panels=get('model-panels');panels.replaceChildren();
     for(const model of ['gpt-image-2.6-sunburst','gpt-image-2.6-flare']){
       const row=c.candidates.find(r=>r.model===model&&r.replicate===take);
       if(!row)throw Error('Missing fixed candidate');
       const panel=document.createElement('section');panel.className='panel';panel.dataset.model=model;
       const title=document.createElement('h3');title.textContent=model+' · 第 '+take+' 次';
       const scene=document.createElement('div');scene.className='scene';
       const image=document.createElement('img');image.src=row.raw+'?sha='+row.sha256;
       image.alt=c.label+' '+model+' 原生 '+row.native_size.join('×')+' PNG';
       image.dataset.sha256=row.sha256;scene.append(image);
       const time=document.createElement('p');time.textContent='CLI 實測 '+row.elapsed_seconds.toFixed(3)+' 秒 · '+row.native_size.join('×')+' · 作者尚未驗收';
       const note=document.createElement('p');note.textContent='Astra 匿名靜格觀察：'+row.observation;
       const link=document.createElement('a');link.href=image.src;link.target='_blank';link.textContent='開啟這張原圖';
       panel.append(title,scene,time,note,link);panels.append(panel);
     }
   }
   get('model-case').onchange=render;get('model-take').onchange=render;render();
   if(query.get('models')==='R040'){section.open=true;requestAnimationFrame(()=>section.scrollIntoView());}
   section.dataset.ready='true';
 }).catch(error=>{section.hidden=false;get('model-status').textContent='本輪模型比較資料未載入：'+error;});
})();
