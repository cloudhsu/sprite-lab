"""Publish retained R040 measurements and static comparison data, without art edits."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
APP=HERE.parents[2]
ROOT=APP.parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def write(p,s):
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',n)


def main():
    measured=read(HERE/'measurements.json');review=read(HERE/'reviews/astra-blind.json')
    key=read(HERE/'blind-key.json')['mapping']
    codes={x['job_id']:x['blind_id'] for x in key};verdicts={x['blind_id']:x for x in review['rows']}
    rows=[]
    for row in measured['rows']:
        code=codes[row['job_id']];judgement=verdicts[code]
        rows.append({**row,'blind_id':code,'ai':judgement})
    if len(rows)!=12:raise ValueError('Expected completed fixed batch')
    summary=[]
    for model in ('gpt-image-2.6-sunburst','gpt-image-2.6-flare'):
        group=[r for r in rows if r['model']==model]
        stats=next(s for s in measured['per_model'] if s['requested_model']==model)
        summary.append({**stats,'ai_reviewed_candidates':len(group),
            'candidates_with_visible_guide_deviation':sum(r['ai']['visible_guide_deviation_flag'] for r in group),
            'human_reviews':0,'owner_acceptances':0})
    save(HERE/'outcome-A02.json',{'status':'COMPLETED_EXPLORATORY_STATIC_COMPARISON',
        'supersedes_current_reading_of':'status.json (historical preauthorization status retained)',
        'completed_at_utc':datetime.now(timezone.utc).isoformat(),
        'packet_sha256':sha(HERE/'packet-v2.json'),'cli_invocations':12,'image_returns':12,
        'API_failures':0,'HTTP_attempts':'UNKNOWN','raw_candidates':12,'independent_cases':2,
        'per_case_model_replicates':3,'basic_mechanical_passes':12,
        'AI_reviewed_candidates':12,'candidates_with_visible_guide_deviation':9,
        'per_model':summary,'human_reviews':0,'owner_acceptances':0,'repairs_attempted':0,
        'new_complete_animation_clips':0,'action_direction_production_coverage_changed':False,
        'elapsed_batch_seconds':measured['batch']['elapsed_wall_seconds'],
        'actual_cost_usd':None,'usage_tokens':None,'provider_returned_model':'UNKNOWN',
        'parent_hold_restored_exactly':measured['batch']['parent_hold_restored_exactly'],
        'limits':['First-pass only; no repair-cycle delivery comparison','n=3 per cell; no general success-rate claim',
            'Visible guide deviations are flags; earlier owner acceptance of relaxed free-arm poses is not revoked',
            'Hidden grip/hand/boot identity and weight bearing remain unknown'],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    save(HERE/'reviews/unblinded-mapping.json',{'review_before_key_open':True,'blind_review_sha256':sha(HERE/'reviews/astra-blind.json'),
        'key_sha256':sha(HERE/'blind-key.json'),'rows':rows,'summary':summary})
    # Same whole-canvas scale is used for every presentation image. Production raw is untouched.
    pair_images=[]
    for case in ('SE-F05','W-F01'):
        for rep in range(1,4):
            board=Image.new('RGBA',(1024,556),'#172936');d=ImageDraw.Draw(board)
            for col,model in enumerate(('gpt-image-2.6-sunburst','gpt-image-2.6-flare')):
                row=next(r for r in rows if r['case']==case and r['replicate']==rep and r['model']==model)
                d.text((col*512+12,9),f"{model.split('-')[-1]} / {case} / A{rep:02} / {row['elapsed_wall_seconds']:.2f}s",fill='white')
                with Image.open(ROOT/row['raw_path']) as im:
                    board.alpha_composite(im.convert('RGBA').resize((512,512),Image.Resampling.LANCZOS),(col*512,40))
            p=HERE/f'previews/{case}-A{rep:02}-models.png';board.save(p);pair_images.append(p)
    table=Image.new('RGB',(1200,580),'#f2f4ed');d=ImageDraw.Draw(table)
    d.text((45,30),'同設定、同兩案例：每模型 6 次 CLI 實測耗時',font=font(33),fill='#203c42')
    for i,s in enumerate(summary):
        y=110+i*170;name=s['requested_model'].split('-')[-1]
        d.text((45,y),name,font=font(37),fill='#203c42')
        d.text((310,y),f"中位 {s['seconds']['median']:.2f} 秒",font=font(37),fill='#203c42')
        d.text((45,y+60),f"範圍 {s['seconds']['min']:.2f}–{s['seconds']['max']:.2f} 秒；回圖 6/6",font=font(29),fill='#45636a')
    d.text((45,470),'這不是純模型推論時間。實際 token 用量與費用未取得。',font=font(28),fill='#45636a')
    d.text((45,520),'兩個案例、每格三次，僅作本輪探索；作者尚未驗收。',font=font(28),fill='#45636a')
    table.save(HERE/'previews/timing-table.png')
    write(HERE/'RESULTS.md','''# R040｜同一底稿的 GPT 2.6 單格比較結果

2026-12-15｜12 個具名 CLI 工作全部執行；原 Luna、原 Astra。這是首次草稿對照，作者尚未驗收。

| 指標 | Sunburst | Flare | 分母與限制 |
|---|---:|---:|---|
| 服務成功回圖 | 6 | 6 | 各 6 次 CLI；HTTP 內部重試次數未知 |
| PNG／1024尺寸／具有透明像素 | 6 | 6 | 基本機械檢查，不驗人體或邊緣乾淨 |
| CLI 耗時中位數 | 22.83 秒 | 11.71 秒 | 各含 SE/W 每案三次；非純模型推論 |
| CLI 耗時範圍 | 20.83–25.79 秒 | 8.82–15.10 秒 | 本輪環境與設定，未量 CPU 負載因果 |
| AI 看過的候選 | 6 | 6 | 原 Astra 先匿名判讀，再揭盲 |
| 至少一項可見導引差異 | 3 | 6 | 每張只計一次；差異旗標不直接作美術退件 |
| 作者／人工檢視 | 0 | 0 | 作者尚未驗收；不能把 root／Astra 當人工 |

本批 209.972 秒，逐工作耗時合計 209.336 秒；角色等待、預審與收存另計。實際費用、usage、服務回傳模型快照和 request ID 未由原 CLI 提供，維持 UNKNOWN，不用時間估帳單。

## 這次看見什麼

- W：Sunburst 三張均支持近側空手與部分武器遮擋；遠握維持 UNKNOWN。Flare 的 C05/C10 鼻尖、胸襟與靴尖朝右前，武器展露腿前；這是面向與遮擋偏差，不能直接說成解剖學左手持劍。另一張 C01 面向左但胸面開、前靴投影與導引不同。
- SE：Flare 三張都有彎肘，肘卻向左後外張、握點收近腰腹；只判斷「有彎」會漏掉出劍方向。Sunburst 形體占幅較接近導引，但空手偏低，C03 肘前伸量較弱；C07/C12 的精確肘心／角度仍未知。
- 十二張正常棋盤底未見明確骨架色線／標籤殘留，髮、鞋、刃尖在畫布內。極淡 Alpha 邊、掌內握法、被遮關節、解剖鞋別與承重仍未知。

作者曾接受舊 R001 空手自然下垂，這份比較不撤銷該接受。新圖的空手導引差異只記錄，不替作者判美術去留；原 B 的接受也不轉移到新圖。

## 下一步

在這兩個難格，Sunburst 是較接近導引的後續候選；Flare 這批回圖較快。尚無足夠證據推廣到完整八方向、其他動作或交付成本。

下一輪可固定一個模型，只改身份參考的姿勢資訊，檢查 W 被 SE 身份圖帶偏是否減少；或者先對同相機可見肘／握點補充導引。需要新契約、原角色預審及預算。本批十二次已結束，沒有追加圖或修補。
''')
    write(HERE/'WORKFLOW-A02.md','''# R040 執行續記 A02

原 WORKFLOW.md、status.json、兩次啟動限制與所有凍結封包保留。現況以 outcome-A02.json 與 RESULTS.md 為準。

1. 使用者直接回覆「可以使用」，授權既有十二項付費 API 工作。另存 owner-authorization-A01.json；root 複查 packet hash、22 份綁定來源、12 個目的地及父 hold，均與預審相符，未讀取金鑰。
2. 原 Luna 以相同 wrapper/CLI 執行完整批次，沒有新增或替代會話、改提示、改參照或重送候選。每案每模型三次完成，12 張回圖；wrapper 保存每張 raw、日誌、UTC 起終、monotonic 耗時及實際尺寸/Alpha，父 hold 原 bytes 復原。
3. root 逐位元複製到主專案研究目錄；同名既有檔須全等，原 worker 檔保留，custody.json 逐檔記 source、目的地和 hash。無縮放、去背、改 Alpha 或修圖。
4. 機械檢查 12/12 通過 PNG、1024 和透明/非空像素。另量 Alpha16 外框與邊界作描述旗標；不由外框推骨長，不把透明當無髒邊。
5. 以固定匿名標籤 C01–C12 及整張等比展示交原 Astra。review-packet 與兩張導引固定；Astra 先判讀，root 收到十二列判定後才開 blind-key。匿名原圖、對照板、原始判定與揭盲表分開保存。
6. AI 記錄 9/12 有至少一項可見導引差異；Sunburst 3、Flare 6。這包含空手姿勢等差異，不是 9 張作者退件。W 面向偏差、SE 肘外張及不可見握持分欄；作者／人工審閱仍 0。
7. 既有 Pose 網頁新增本輪靜格模型比較區，按案例與重複次數看兩模型、原生 PNG、導引、耗時及觀察。原動畫和 64 槽選用表不改，重複生成不能排成連續動作。
8. P018 整理「有彎肘仍可能出錯相位」的新發現，六張真實圖卡，Threads 沿 Muse 三段形式，維持草稿。跨模型結論另連 comparisons/CMP002，避免將方法與模型分母混算。

本輪改善的是模型/提示/輸入/耗時可追溯性，並找到下一個可控制的誤差來源；尚未完成修補迴圈、完整動畫或八方向驗證。沒有額外生成預算沿用。
''')
    cases=[]
    for case,label in [('SE-F05','SE／F05 彎肘主斬'),('W-F01','W／F01 遠手遮擋站姿')]:
        selected=[r for r in rows if r['case']==case]
        cases.append({'id':case,'label':label,'guide':f'../research/experiments/R040/inputs/{case}-guide1024.png',
            'candidates':[{'model':r['model'],'replicate':r['replicate'],'blind_id':r['blind_id'],
                'raw':'../'+str(Path(r['raw_path']).relative_to(APP.name)).replace('\\','/'),
                'sha256':r['mechanical']['sha256'],'elapsed_seconds':r['elapsed_wall_seconds'],
                'observation':r['ai']['observation'],'native_size':r['mechanical']['size']} for r in selected]})
    projection={'id':'POSE-R040-STATIC-MODEL-COMPARISON','kind':'STATIC_COMPARISON_NOT_ANIMATION',
        'status':'兩案各模型三張首次草稿；作者尚未驗收。',
        'cases':cases,'summary':summary,
        'source':'../research/experiments/R040/RESULTS.md',
        'limits':'重複候選不組成動畫；掌指／遮住握持未知。耗時含 CLI 開銷，實際費用未取得。'}
    save(APP/'viewer/model-comparison.json',projection)
    cmp=ROOT/'comparisons/research/experiments/CMP002'
    save(cmp/'result-A02.json',{'status':'COMPLETED_EXPLORATORY','raw_owner':'sprite-pose-lab/research/experiments/R040',
        'outcome_path':'sprite-pose-lab/research/experiments/R040/outcome-A02.json',
        'outcome_sha256':sha(HERE/'outcome-A02.json'),'per_model':summary,'independent_cases':2,
        'limitations':['first-pass only','n=3 per cell','no human acceptance','hidden anatomy unknown']})
    write(cmp/'RESULTS-A02.md','''# CMP002 結果續記 A02

2026-12-15：前置 README 描述的未執行狀態已由新授權及執行結果續接；原記錄保留。

兩個固定案例 × Sunburst/Flare × 三次，共 12 CLI/12 raw。人物來源與原圖歸 [Pose R040](../../../../sprite-pose-lab/research/experiments/R040/RESULTS.md)。本目錄不複製另一套原圖。

同案例兩模型使用相同提示、有序參照、1024、medium、透明 PNG。這輪 Flare 中位 11.71 秒，Sunburst 22.83 秒；無 usage/實際帳單，不判哪個更省錢。Astra 先匿名評十二候選，W 遠握未知、SE 肘方向與面向分開。Sunburst 在本兩案較接近導引，不代表完整動畫或跨方向已驗證。

模型差異僅指本次明確 requested model 的服務結果；提供者未回傳 backend snapshot。舊 built-in 模型未知，不作同一基準控制組。首次草稿比較未含修補循環，不能宣稱交付品質或可用成本優勝。新 P018 引用本結果，暫不另湊 C 系列重複文章。
''')
    print(json.dumps({'raw_candidates':12,'paired_previews':len(pair_images),'static_viewer_data':str(APP/'viewer/model-comparison.json'),'new_animation_clips':0}))


if __name__=='__main__':main()
