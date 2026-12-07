'use strict';
const reviewInput=new URLSearchParams(location.search).get('review')==='A01'?'reviews/ASTRA-A01-stories.json':'stories.json';
const ready=Promise.all([fetch(reviewInput,{cache:'no-store'}).then(r=>r.json()),fetch('/viewer/catalog.json',{cache:'no-store'}).then(r=>r.json())]);
const escapeHTML=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const asset=path=>'/'+path;
const conceptPath=name=>asset('evidence/publications/DEVLOG-20261126/assets/'+name+'-concept.png');
const labels={1:['初期合成','完整手劍檢查'],2:['初期持劍手','握持局部對照'],3:['完整來源','半透明合成對照'],4:['左上觀察角度','右下觀察角度'],5:['固定身體的試作','全身主斬的試作'],6:['三維色塊導引','另一視角的線稿'],7:['左上完整手劍導引','右下完整手劍導引'],8:['分層產圖路線','整格產圖路線'],9:['曾指出空手錯誤','後續左手局部修正'],10:['曾否定的轉腕試作','整臂多視角導引'],11:['左手多視角參考','後續局部產圖'],12:['AI人物原圖','純二維重播對照'],13:['較早的雙靴試作','非對稱鞋楦導引'],14:['起始站姿','主斬相位'],15:['舉劍過頭','主斬相位'],16:['左上主斬試作','右下主斬試作'],17:['修正前肩袖關係','新增獨立肩甲後'],18:['錯位肩甲試作','依實際肩位登錄'],19:['東北方向試作','西北方向試作'],20:['較早的修靴試作','後續肩甲試作'],21:['正式合成圖','同一格透視檢查'],22:['現有攻擊站姿','現有攻擊主斬']};
function picture(ref,caption,focus){let img=`<img src="${asset(ref.path)}" alt="${escapeHTML(caption)}">`;if(focus){const[x,y,w,h]=focus;img=`<div style="width:100%;aspect-ratio:${w}/${h};position:relative;overflow:hidden"><img src="${asset(ref.path)}" alt="${escapeHTML(caption)}" style="position:absolute;width:${1254/w*100}%;height:${1254/h*100}%;max-width:none;left:${-x/w*100}%;top:${-y/h*100}%;object-fit:fill"></div>`;}return `<div class="evidence"><figure>${img}</figure><figcaption>${escapeHTML(caption)}</figcaption></div>`;}
function tiles(images){return `<div class="directions-grid">${images.map(x=>`<div class="sprite-tile"><img src="${x.image}" alt="${escapeHTML(x.label)}"><span>${escapeHTML(x.label)}</span></div>`).join('')}</div>`;}
function boxes(rows){return `<div class="flow">${rows.map(([title,text])=>`<div class="step"><span class="num">●</span><div><h3>${escapeHTML(title)}</h3><p>${escapeHTML(text)}</p></div></div>`).join('')}</div>`;}
function dataTable(rows){return `<div class="data-table">${rows.map(([title,text])=>`<div class="data-row"><strong>${escapeHTML(title)}</strong><span>${escapeHTML(text)}</span></div>`).join('')}</div>`;}
window.renderSocialCard=async(number,page)=>{
 const [data,catalog]=await ready;const story=data.stories.find(s=>s.number===number);if(!story)throw Error('Unknown story');
 const card=document.getElementById('card'),refs=story.evidence;const last=refs.at(-1),e=escapeHTML;
 let html='',kind='開發預覽・AI 協作',className='';
 const header=title=>`<h1 class="title">${e(title)}</h1>`;
 if(page===1){
  className='cover';kind=story.cover_kind||(story.cover_evidence?'實際研究圖與說明・未修改人物':'AI 概念插畫・非遊戲實錄');
  const theme=(story.series_theme||data.series_theme).split('｜');
  html=`<p class="series-eyebrow">${e(theme[0])}</p><h1 class="series-title">${e(theme.slice(1).join('｜'))}</h1><h2 class="episode-title">${e(story.title)}</h2><p class="lede">${e(story.problem)}</p><div class="cover-art"><img src="${story.cover_evidence?asset(story.cover_evidence.path):conceptPath(story.concept)}" alt="主題配圖"><span class="art-label">${e(story.cover_caption||'概念示意，並非實際工作現場或完成角色素材。')}</span></div><p class="caption">${e(story.change)}</p>`;
 }else if(page===2){
  if(story.problem_boxes){kind='資料說明圖・依保留紀錄整理';html=header('先看當時的問題')+`<p class="lede">${e(story.problem)}</p>`+boxes(story.problem_boxes)+`<div class="note">${e(story.problem_remaining||story.remaining)}</div>`;}
  else html=header('先看當時的問題')+`<p class="lede">${e(story.problem)}</p>`+picture(refs[0],story.problem_evidence_caption||(refs[0].kind==='GEOMETRY_GUIDE'?'保留的三維導引／非人物成品':'保留的實際開發試作'))+`<p class="caption">${e(story.problem_remaining||story.remaining)}</p>`;
 }else if(page===3){
  const pairLabels=story.pair_labels||labels[number],pair=story.pair_evidence||refs;
  if(story.comparison_rows){kind='關係說明圖・依保留紀錄整理';html=header('把關係分開看')+`<p class="lede">${e(story.change)}</p>`+dataTable(story.comparison_rows)+`<div class="note">${e(story.remaining)}</div>`;}
  else html=header('把畫面放在一起看')+`<p class="lede">${e(story.change)}</p><div class="pair">${picture(pair[0],pairLabels[0],story.focus_box)}${picture(pair[1],pairLabels[1],story.focus_box)}</div><div class="note">${e(story.comparison_caption||story.remaining)}</div>`;
 }else if(page===4){
  kind='流程說明圖・依實驗紀錄繪製';
  html=header('這次怎麼處理')+`<div class="flow">${story.steps.map(([title,text],i)=>`<div class="step"><span class="num">${i+1}</span><div><h3>${e(title)}</h3><p>${e(text)}</p></div></div>`).join('')}</div><div class="concept-band"><img src="${story.flow_evidence?asset(story.flow_evidence.path):conceptPath(story.concept)}" alt="流程配圖"><p>${e(story.change)}<br><small>${e(story.flow_caption||'插畫為概念示意。')}</small></p></div>`;
 }else if(page===5){
  className='result';html=header('這輪結果與保留問題');
  if(story.result_rows){kind='結果說明圖・依實驗紀錄整理';html+=`<p class="lede">${e(story.change)}</p>`+dataTable(story.result_rows);}
  else if(number===19){const n=data.numeric_assertions;kind='統計說明圖・肩甲修正單輪';html+=`<p class="lede">以下是同一輪肩甲修正的不同計數。</p><div class="metric-grid">${[[n.calls,'次實際產圖呼叫'],[n.returned,'份對應原圖取回'],[n.used,'次來源進入選版'],[n.unselected,'次來源未採用']].map(([v,label])=>`<div class="metric"><strong>${v}</strong><span>${label}</span></div>`).join('')}</div><p class="lede">回圖、採用與畫對，要分開判斷。</p>`;}
  else if(number===16){const v=catalog.versions.find(v=>v.id==='R015-V001'),dirs=['N','NE','E','SE','S','SW','W','NW'];html+=`<p class="lede">八方向沿用共同主斬相位，分別產出與合成。</p>`+tiles(dirs.map(d=>({image:v.directions[d].frames[4].image.replace('../','/'),label:d})));}
  else if(number===15){const v=catalog.versions.find(v=>v.id==='R014-V007');html+=`<p class="lede">左上方向的真實八相位試作，首尾明確重用。</p>`+tiles(v.directions.NW.frames.map((f,i)=>({image:f.image.replace('../','/'),label:['持劍','蓄力','過頭','前踏','主斬','隨揮','回收','回站姿'][i]})));}
  else if(number===22){kind='動作規劃示意・不是新動畫';html+=`<p class="lede">目前有攻擊試作，其他動作仍是規劃。</p><div class="plan-grid">${[['第一段攻擊','已有八方向試作'],['待機','三格試作提案'],['第二段攻擊','規劃中'],['第三段攻擊','規劃中'],['移動','規劃中'],['衝刺','規劃中'],['施法','規劃中'],['受傷','規劃中']].map(([name,state],i)=>`<div class="plan-cell ${i===0?'current':''}"><h3>${name}</h3><span>${state}</span></div>`).join('')}</div>`;}
  else{html+=`<p class="lede">${e(story.change)}</p>`+picture(last,last.kind==='GEOMETRY_GUIDE'?'保留的結構導引／非最終成品':'保留的後續開發試作');}
  html+=`<div class="note">${e(story.remaining)}</div>`;
 }else if(page===6){
  className='takeaway';kind='實驗心得・不代表普遍保證';html=header('這次留下的經驗')+story.lesson.map((text,i)=>`<div class="lesson"><span>0${i+1}</span><div>${e(text)}</div></div>`).join('')+`<div class="note">${e(story.remaining)}</div>`;
 }else throw Error('Unknown page');
 card.className='card '+className;
 card.innerHTML=`<header class="bar"><span>AI 精靈圖實驗日誌</span><span class="page">${String(page).padStart(2,'0')} / 06</span></header><main class="content">${html}</main><footer class="footer"><span>${e(kind)}</span><span>逐步試作，保留問題</span></footer>`;
 await document.fonts.ready;await Promise.all([...card.querySelectorAll('img')].map(image=>image.decode()));
 const content=card.querySelector('.content'),footer=card.querySelector('.footer');const overflow=content.scrollHeight>content.clientHeight+3||footer.getBoundingClientRect().bottom>1350;
 return {number,page,overflow,contentHeight:content.clientHeight,scrollHeight:content.scrollHeight,kind,seriesTheme:story.series_theme,text:card.innerText,images:[...card.querySelectorAll('img')].map(x=>({url:x.src,width:x.naturalWidth,height:x.naturalHeight}))};
};
