"""Append observed results; never rewrite raw, preflight or execution receipts."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;LAB=HERE.parents[2];ROOT=LAB.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
summary=json.loads((HERE/'execution-summary.json').read_bytes())
memory=json.loads((HERE/'memory-scope-amendment-A01.json').read_bytes())
stats={'id':'COMFY-R003-STATISTICS','model_family':'IDKiro/sdxs-512-dreamshaper','graph_submission_attempts':summary['graph_submission_attempts'],
       'acknowledged_graphs':summary['accepted_graph_submissions'],'completed_jobs':summary['completed_jobs'],
       'raw_artifacts_saved':summary['raw_artifacts_saved'],'decoded_PNGs':summary['returned_PNGs'],'valid_opaque_512_canvases':summary['valid_opaque_512_canvases'],
       'fresh_owned_sampler_observations':summary['sampler_start_observations'],'automatic_retries':0,'GPT_builtin_calls':0,'OpenAI_API_calls':0,
       'owner_reviews':0,'owner_acceptances':0,'owner_status':'NOT_REVIEWED','owner_label':'作者尚未驗收',
       'program_image_check_passes':{'numerator':2,'denominator':2,'criterion':'Exact artifact bytes, PNG decoded, RGB512², fresh matching sampler event; not anatomy or RAM gate.'},
       'AI_candidate_issue_flags':{'numerator':2,'denominator':2,'criterion':'Astra noted unclear left empty hand and smooth/antialiased rendering; not owner rejection.'},
       'resource_gate':'UNVERIFIED_FOR_ACTUAL_WORKER_DURING_JOBS','per_job_worker_peak_rss':'UNKNOWN',
       'preparation_failures':{'bridge_import_failure':1,'initial_unit_temp_permission_errors':2,'blocked_preflight_versions':2,
                              'single_connection_download_interrupted':1,'image_generation_failures':0},
       'failure_scope':'Preparation events and unit errors are separate from generation attempts; zero image failures does not mean art success.',
       'timings':[{'job_id':r['job_id'],'server_execution_seconds':r['history_execution_seconds'],
                   'submit_to_saved_readback_seconds':r['submit_to_saved_readback_seconds']} for r in summary['jobs']],
       'limits':['n=2, different seeds, first and subsequent runs; no stable speed benchmark.','No mask editing/pose control/animation/128² native pixel output.'],
       'sources':{name:sha(HERE/name) for name in ('execution-summary.json','astra-results.json','memory-scope-amendment-A01.json','taesd-bridge.json')}}
write(HERE/'statistics.json',stats)
lines=['# R003｜結果與限制','',
       '本機ComfyUI0.49.0 CPU完成SDXS-512-DreamShaper兩次單步文字生圖。兩張原圖是512×512 RGB PNG，原位元與實際SaveImage artifact相同。沒有Luna內建或OpenAI API呼叫。','',
       '| 候選 | 種子 | 服務端執行秒 | 提交至保存讀回秒 | 原圖 |', '| --- | --- | --- | --- | --- |']
for i,r in enumerate(summary['jobs']):lines.append(f'| {r["job_id"]} | {42+i} | {r["history_execution_seconds"]:.3f} | {r["submit_to_saved_readback_seconds"]:.3f} | 512² RGB PNG |')
lines.extend(['','服務端時間含該次圖的節點執行；客戶端時間另含連線／排隊／保存與讀回。第二次可重用載入與文字編碼快取，但取樣節點確有重新執行。不是純模型forward計時，也不是穩定速度統計。','',
              '## 記憶體更正','',
              '原收據17,514,496 bytes來自Windows venv啟動器，不能當模型程序RAM。事後鎖定8188的真正worker，當時RSS2,071,089,152 bytes、OS程序生命週期peak_wset2,974,564,352 bytes；兩次各自的峰值UNKNOWN，執行期8GiB保護對worker未驗證。原收據與更正分開保留，不回寫假裝當時量對。','',
              '## 圖片與接受','',
              '兩張有白髮、全身與朝下的劍；Astra指出畫面右側手掌收緊並與斜長深色物件重疊，左手放空讀不清楚。盔甲漸層與抗鋸齒明顯，尚未證明像素工藝或手指接觸正確。兩張作者尚未驗收。','',
              '程式輸出檢查2/2通過，只代表原圖格式／大小／來源與新取樣證據；AI標問題候選2/2另列，不當使用者否決；作者接受0/2是未審閱，不是0%模型成功率。','',
              '## 改善與不足','',
              '改善：官方revision與全檔SHA、完整TAESD張量轉接、已審payload逐位元提交、分開的圖／請求分母、真實CPU耗時與候選可重看。','',
              '不足：模型未達預期像素風格，單劍／空手控制不清楚；逐次RAM峰值量測目標錯誤；只有兩個種子，沒有重複速度或局部修圖試驗。','',
              '下一輪先修監測器：用真正listener及子程序，起跑前核身分，分開RSS／private／OS生命期峰值；再決定是否值得做這個小模型的條件控制。imagegen技能已有局部修圖能力，但這輪只有查證，沒有GPT編修結果。',''])
(HERE/'RESULTS.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
(HERE/'WORKFLOW-A01.md').write_text('''# R003執行續記

原WORKFLOW、原預審、raw與收據凍結保留。

6. 分段下載100個區段後核完整三檔官方size／SHA；A02下載753.08秒。保留A01中止prefix與紀錄，完整權重確認後清除1.54GiB可再建分段快取，權重未刪。
7. 首次轉接工具匯入未啟用上游參數解析而走CUDA，0模型呼叫；保存當時source／失敗，再按上游CPU入口修正。134原張量dtype與值逐一相同，完整136鍵／shape通過。
8. R003實際環境／schema／模型hash凍結。原Astra對v1、v2兩次BLOCKED；兩版預審、來源、測試與阻擋保留，修正提出v3。v3七項標準unittest通過，71檔hash具名核准。
9. root以v3來源依序執行seed42／43，各一次；兩個POST均被接受，UUID與取樣事件相符，兩張PNG精確保存，無重試。每張request、history、events、raw與result保留。
10. root檢視發現RAM取樣是啟動器；追加實際listener樹讀回與scope更正，不改原result。這輪逐次worker RAM及資源保護不當PASS。
11. 原Astra覆核兩張raw、位元、請求、時間與畫面問題。統計分圖格式、AI問題與作者未審；同一viewer呈現兩張候選、API/UI工作流及RAM更正。
12. 新增U001草稿，一TXT與六PNG同層；使用真實原圖，不新增產圖呼叫，FB／Threads／IG均未發布。初始化零文章／零呼叫收據繼續描述其當時範圍，不回寫。
''',encoding='utf-8',newline='\n')
for name in ('comfy-stdout.log','comfy-stderr.log'):
    with (HERE/'checks'/(name+'.snapshot')).open('xb') as stream:stream.write((LAB/'runtime'/name).read_bytes())
print(json.dumps({'graph_submissions':stats['acknowledged_graphs'],'PNGs':stats['decoded_PNGs'],'per_job_worker_RAM':'UNKNOWN','owner_acceptances':0}))
