'use strict';
const artView=document.getElementById('art-view'),workflowView=document.getElementById('workflow-view'),progressView=document.getElementById('progress-view');
let reportLoaded=false;
async function loadWorkflowReport(){const target=document.getElementById('workflow-content');try{const response=await fetch('workflow-content.html',{cache:'no-store'});if(!response.ok)throw new Error('HTTP '+response.status);target.innerHTML=await response.text();reportLoaded=true;}catch(error){target.textContent='流程紀錄載入失敗：'+error.message;}}
function setLabView(view){if(!['art','workflow','progress'].includes(view))view='art';artView.hidden=view!=='art';workflowView.hidden=view!=='workflow';progressView.hidden=view!=='progress';for(const button of document.querySelectorAll('[data-lab-view]'))button.setAttribute('aria-pressed',String(button.dataset.labView===view));const url=new URL(location.href);if(view!=='art')url.searchParams.set('view',view);else url.searchParams.delete('view');history.replaceState(null,'',url);if(view==='workflow'&&!reportLoaded)loadWorkflowReport();window.dispatchEvent(new CustomEvent('lab-view-changed',{detail:{view}}));}
for(const button of document.querySelectorAll('[data-lab-view]'))button.addEventListener('click',()=>{document.getElementById('play').textContent==='暫停'&&document.getElementById('play').click();setLabView(button.dataset.labView);});
document.getElementById('refresh-workflows').addEventListener('click',loadWorkflowReport);
setLabView(new URLSearchParams(location.search).get('view')||'art');
