// Read-side stage view. It cannot dispatch generation or record acceptance.
(()=>{'use strict';
 const get=id=>document.getElementById(id),query=new URLSearchParams(location.search);
 const s={data:null,action:query.get('action')||'atk01',direction:query.get('direction')||'NW',run:query.get('run')||'',frame:query.get('frame')||'CLIP',stage:query.get('stage')||'design',loading:false};
 const execution={NOT_STARTED:'未開始',PLANNED:'已規劃',IN_PROGRESS:'進行中',DONE:'已執行',STOPPED:'已停止'};
 const verdict={NOT_RUN:'未檢查',PASS:'本項通過',FAIL:'未通過',REVIEW:'待複核',UNKNOWN:'未知',NOT_APPLICABLE:'不適用'};
 const owners={NOT_REVIEWED:'未審閱',PENDING:'待審閱',ACCEPTED:'已接受',ACCEPTED_WITH_FLAWS:'接受並保留缺點',REJECTED:'已否決'};
 const kind={AI_RAW:'AI原始回圖',PROMPT:'實際提示詞',INPUTS:'輸入參考與hash',EXECUTION:'工具呼叫結果',STATISTICS:'實際統計',GUIDE_ONLY:'3D導引／不是人物成品',REGISTRATION_PREVIEW:'含3D定位預覽／不是成果',COORDINATES:'鎖定座標診斷圖',RECIPE:'正式層座標配方',FINAL_TRIAL_NOT_ACCEPTED:'最終PNG／未驗收試驗',FORMAL_LAYER:'正式2D來源圖層',CHECK:'程式檢查',AI_REVIEW:'Astra視覺審查',AUTOMATIC_QC:'自動QC／非人工驗收',CONTRAST_PREVIEW:'成品深淺底檢查',FROZEN_INVENTORY:'凍結清單／不代表合格',RECORD:'紀錄'};
 const make=(tag,text,cls)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;};
 const link=(text,path)=>{const a=make('a',text+' ↗');a.href=new URL('../'+path,location.href);a.target='_blank';a.rel='noopener';return a;};
 const options=(el,rows,value)=>{el.replaceChildren();for(const [id,text] of rows){const op=make('option',text);op.value=id;el.append(op);}el.value=rows.some(v=>v[0]===value)?value:rows[0]?.[0]||'';return el.value;};
 const selectedRun=()=>s.data.runs.find(r=>r.id===s.run&&r.action===s.action&&r.direction===s.direction);
 const empty=()=>({execution:'NOT_STARTED',verdict:'NOT_RUN',summary:'此階段尚未執行，沒有以占位圖代替產物。',artifacts:[],owner_review:{status:'NOT_REVIEWED'}});
 function rowFor(run,stage){if(!run)return empty();if(s.frame==='CLIP')return run.clip_stages[stage]||empty();const rows=run.records.filter(r=>r.stage===stage&&(r.frame===s.frame||(r.frame==='CLIP'&&(r.frame_coverage||[]).includes(s.frame))));return rows.at(-1)||empty();}
 function statusText(row){return `${execution[row.execution]||row.execution} · ${verdict[row.verdict]||row.verdict}`;}
 function tone(row){return row.verdict==='FAIL'?'fail':row.verdict==='PASS'?'pass':['REVIEW','UNKNOWN'].includes(row.verdict)?'review':'';}
 function writeURL(){const u=new URL(location.href);for(const [key,value] of Object.entries({action:s.action,direction:s.direction,run:s.run,frame:s.frame,stage:s.stage})){if(value)u.searchParams.set(key,value);else u.searchParams.delete(key);}history.replaceState(null,'',u);}
 function render(){
  if(!s.data)return;
  const data=s.data;s.action=options(get('progress-action'),data.actions.map(a=>[a.id,a.id+' · '+a.label]),s.action);s.direction=options(get('progress-direction'),data.directions.map(d=>[d,d]),s.direction);
  const action=data.actions.find(a=>a.id===s.action),matches=data.runs.filter(r=>r.action===s.action&&r.direction===s.direction);
  s.run=options(get('progress-run'),[['','新製作／尚未展開'],...matches.map(r=>[r.id,r.label])],s.run);
  const run=selectedRun();let frames=run?.frame_ids;
  if(!frames){const n=action.frame_count||action.proposed_frame_count||0;frames=Array.from({length:n},(_,i)=>'F'+String(i+1).padStart(2,'0'));}
  s.frame=options(get('progress-frame'),[['CLIP','整段／涵蓋度'],...frames.map(f=>[f,f])],s.frame);
  get('progress-summary').textContent=`${data.actions.length}種動作／${data.summary.planned_directional_clips}段方向動畫規劃；已接受完整方向 ${data.summary.accepted_completed_clips}。${data.summary.note}`;
  const count=action.frame_count?`${action.frame_count}格`:(action.proposed_frame_count?`${action.proposed_frame_count}格試驗方案／未定稿`:'格數待設計');
  get('progress-context').textContent=`${action.id}／${s.direction}：${count}。${run?(run.kind==='HISTORICAL_IMPORT'?'目前查看歷史試驗；成品投影失敗，不能當新八格已完成。':'目前查看已留存的實際步驟，規劃不等於已產圖。'):'新製作尚無實際步驟紀錄；已知基準問題仍待處理。'}`;
  get('progress-example').hidden=!(s.action==='atk01'&&s.direction==='NW'&&s.run!=='R009');
  if(!data.stages.some(v=>v.id===s.stage))s.stage='design';
  get('progress-stages').replaceChildren();
  data.stages.forEach((stage,i)=>{const row=rowFor(run,stage.id),button=make('button',undefined,'progress-stage');button.dataset.stage=stage.id;button.setAttribute('aria-pressed',String(s.stage===stage.id));button.append(make('small',String(i+1).padStart(2,'0')),make('strong',stage.label),make('span',statusText(row),'progress-state '+tone(row)));if(s.frame==='CLIP'&&row.expected)button.append(make('small',` · ${row.coverage}/${row.expected}格`));button.addEventListener('click',()=>{s.stage=stage.id;render();});get('progress-stages').append(button);});
  const stage=data.stages.find(v=>v.id===s.stage),row=rowFor(run,s.stage);get('progress-stage-title').textContent=stage.label;get('progress-stage-status').textContent=statusText(row);get('progress-stage-status').className='progress-state '+tone(row);
  get('progress-stage-summary').textContent=row.summary;get('progress-stage-reason').textContent=(row.reason?row.reason+' ':'')+'本階段應留存：'+stage.deliverable;
  get('progress-owner').textContent='使用者審閱：'+(owners[row.owner_review?.status]||'未審閱')+(row.owner_review?.scope_label?'（'+row.owner_review.scope_label+'）':'')+'。程式結果與使用者接受分開記。';
  get('progress-checks').replaceChildren();for(const c of row.checks||[])get('progress-checks').append(make('li',c.name+'：'+(verdict[c.verdict]||c.verdict)));
  get('progress-record-links').replaceChildren();if(row.owner_review?.source?.integrity==='OK')get('progress-record-links').append(link('使用者決策原文',row.owner_review.source.path));if(run){get('progress-record-links').append(link('本筆原始紀錄',run.journal));if(run.art_view){const a=make('a','到圖像頁看最終圖與實際圖層 ↗');a.href=run.art_view;get('progress-record-links').append(a);}}
  get('progress-artifacts').replaceChildren();const seen=new Set();let countArts=0;
  for(const item of row.artifacts||[]){if(seen.has(item.path))continue;seen.add(item.path);const card=make('article',undefined,'progress-artifact');
   if(item.integrity==='OK'){const a=link('',item.path);a.textContent='';if(item.image){const im=make('img');im.src=a.href;im.alt=kind[item.kind]||item.kind||'階段產物';im.className='checker';im.loading='lazy';a.append(im);}else a.append(make('span','↗','file-symbol'));card.append(a);}
   const info=make('div',undefined,'file-info');info.append(make('strong',kind[item.kind]||item.kind||'紀錄'),make('code',item.original_path||item.path),make('code',item.integrity==='OK'?'SHA256 '+item.sha256.slice(0,16)+'…':'來源檢查：'+item.integrity));card.append(info);get('progress-artifacts').append(card);countArts++;
  }
  get('progress-evidence-empty').textContent=countArts?'圖片與紀錄都可點開；定位圖、正式成品及原始回圖依用途標示。':(row.partial?'請選特定格查看已留存產物；整段尚未完成。':'此階段尚無產物。');
  get('progress-journal').replaceChildren();if(!run)get('progress-journal').append(make('p','開始實作後，這裡會逐步列出輸入、輸出、結果與退回原因。','muted'));
  for(const ev of run?.records||[]){const block=make('div',undefined,'progress-journal-row'),label=make('div');label.append(make('strong',ev.frame+'／'+(data.stages.find(v=>v.id===ev.stage)?.label||ev.stage)),make('small',(ev.recorded_at_utc||'歷史紀錄依階段整理')+(ev.actor?' · '+ev.actor:'')));const body=make('div');body.append(make('p',ev.summary),make('small',statusText(ev)+(ev.reason?' · '+ev.reason:'')));const sources=make('details'),sourceTitle=make('summary','當時的圖片／提示詞／決策來源');sources.append(sourceTitle);const links=make('div',undefined,'progress-links');const seen=new Set();for(const item of ev.artifacts||[]){if(item.integrity==='OK'&&!seen.has(item.path)){seen.add(item.path);links.append(link(kind[item.kind]||item.kind||'紀錄',item.path));}}if(ev.owner_review?.source?.integrity==='OK')links.append(link('使用者決策原文',ev.owner_review.source.path));sources.append(links);if(links.children.length)body.append(sources);block.append(label,body);get('progress-journal').append(block);}
  get('progress-updated').textContent=`資料更新：${data.generated_at_utc}。頁籤開啟時每20秒重新讀取；來源異常 ${data.warnings.length}項。`;
  get('progress-error').hidden=!data.warnings.length;if(data.warnings.length)get('progress-error').textContent='部分來源遺失或hash不符，已隱藏異常圖片；詳見原始紀錄。';writeURL();
 }
 async function load(){if(s.loading)return;s.loading=true;try{const response=await fetch('progress.json',{cache:'no-store'});if(!response.ok)throw Error('HTTP '+response.status);s.data=await response.json();render();}catch(error){get('progress-error').hidden=false;get('progress-error').textContent='進度讀取失敗：'+error.message;}finally{s.loading=false;}}
 for(const [id,key] of [['progress-action','action'],['progress-direction','direction'],['progress-run','run'],['progress-frame','frame']])get(id).addEventListener('change',()=>{s[key]=get(id).value;if(key==='action'||key==='direction'){s.run='';s.frame='CLIP';}if(key==='run')s.frame=s.run==='R009'?'F05':'CLIP';render();});
 get('progress-example').addEventListener('click',()=>{s.run='R009';s.frame='F05';s.stage='compose';render();});get('refresh-progress').addEventListener('click',load);
 window.addEventListener('lab-view-changed',e=>{if(e.detail.view==='progress')load();});
 setInterval(()=>{if(!get('progress-view').hidden&&!document.hidden)load();},20000);
 if(!get('progress-view').hidden)load();
})();
