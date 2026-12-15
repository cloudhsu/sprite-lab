"""Append R054 result records and register both diagnostics in the existing viewer."""
from pathlib import Path
import copy
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
APP=HERE.parents[2]
ROOT=APP.parent
sys.path.insert(0,str(APP/'tools'))
from record_workflow_step import record_event


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def text(p,value):
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(value)


def main():
    report=read(HERE/'results.json')
    review={'reviewer':'existing Astra /root/astra_art_review','status':'LOCAL_IMPROVEMENT_WITH_LIMITS',
        'scope':'S/F02 static native A/B and three backgrounds; not live playback',
        'observation':'On light/teal the stair-step line toward the upper-right armor edge is shorter. Lower-left line and tiny bright/cyan corner remain. Navy/512 wholebody difference is small. Existing armpit tip remains; no obvious new square hole, armor cut, or silhouette break in these static images.',
        'inputs':[{'path':p.relative_to(APP).as_posix(),'sha256':sha(p)} for p in [HERE/'composites/A.png',HERE/'composites/B.png']+list((HERE/'previews').glob('*.png'))],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},'live_1x':'UNKNOWN'}
    save(HERE/'reviews/astra-art.json',review)
    text(HERE/'WORKFLOW.md','''# R054｜放回真正疊序，先放大再切片仍能改善嗎？

2026-12-15｜零新產圖、單案例單候選；局部改善，作者尚未驗收。主版 R051 不變。

1. **固定問題與來源。** 延續 12/08 單臂診斷，這次固定 S/F02 的真實六層，保留原 BODY、袖座、肩甲插層、1254 畫布及座標。24 份來源與程式 hash 在呼叫前凍結。允許區取既有斜線框 `(505,570,553,604)` 與原 R016 replacement scope 交集，不根據候選改框。
2. **預審及修正。** A01 攔下候選配方混入舊來源，以及檢查失敗仍可寫 PASS 的風險；A02 再要求同一次來源複查值同時用於阻擋和收據。原 run.py、run-v2.py、兩份契約及退回保留；A03 精確核准 contract-v3.json/run-v3.py，才執行。
3. **建立唯一候選。** 同一完整 512 右臂先以原 LANCZOS 放大至 1254，再將同一分類以 NEAREST 映到原生畫布切片。只在預定交集替換兩張 RIGHT 的像素；完整父來源保留，其他層、位置、疊序不動。這是局部回貼實驗，不是整臂全面重分片採用。
4. **乾淨透明合成與機械檢查。** A 重播與 R051 儲存圖 RGBA 一致。B 重新從透明畫布疊六層；允許區 1,008 點，實際改 334 點，區外差異 0。兩個新中間層、分類、允許 mask、實際差分和兩份配方全部保留；B 配方記錄當次來源與輸出 hash，未讀取底稿像素。
5. **靜格覆核。** 原 Astra 看三底、原生 A/B 及 512 全身。淺／青底右上半段階梯斜線縮短；左下線段及短折仍在，腋下尖角也保留。深底與全身差異很小；本靜格未見明顯新方洞、肩甲切口或外輪廓斷裂。保留局部候選，不宣稱接縫全消失或人體通過。
6. **放回完整八曝光。** 只替換 F02，另外七曝光原圖保留；90/90/140/65/65/95/110/90 ms，共 745 ms。A、B、並排三個 APNG 共 24 解碼曝光逐 RGBA／時長核對。這是兩條既有攻擊的診斷對照，不是新八方向製作；一倍速主觀感受尚未驗收。
7. **檢視與日誌。** 既有 viewer 加入 R054-CONTROL／R054-CANDIDATE；主 R051 原樣。新增 L057，一份 TXT 與六張真實對照圖卡。Threads 參照 Muse 的新三段草稿：發現／方法／限制。舊文稿不回寫，發布 ledger 不新增事件。

改善的是本格右上斜線；不足是殘留線、原尖角、深底／縮覽差異小及 live 尚未驗收。下一輪先查剩餘線段承載層，不擴本輪 mask；新方向或新相位需重新凍結範圍。
''')
    text(HERE/'STATISTICS.md','''# R054 統計

0 模型呼叫、0 raw、1 個案例、1 控制格、1 候選格、2 張新中間 RIGHT 圖層。24 份綁定輸入不是 24 個樣本。

允許區 1,008 像素、334 點 RGBA 變更，區外 0；Alpha 增加 199 點、減少 117 點。這些是同一候選的像素，不能換算人物成功率。三背景與多尺度也是同一候選的呈現。

三個 APNG（A/B/並排）各八次曝光，共 24 次解碼核對；每段 745 ms。其餘七相位重用。新正式方向產量 0；不重複計入原八向的 64 曝光。

預審 3 輪：2 次 BLOCKED、1 次 APPROVED。AI 靜格覆核 1 候選，局部保留 1；不當作者接受。作者尚未驗收，一倍速感知 UNKNOWN；費用為本輪新產圖 0，不代表 AI 覆核或人工作業成本為零。
''')
    save(HERE/'outcome.json',{'experiment_id':'R054','status':'LOCAL_CANDIDATE_RETAINED',
        'source_result':'results.json','ai_review':'reviews/astra-art.json',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},
        'main_version_replaced':False,'new_image_calls':0,'next':'Attribute remaining lower-left line before any new mask or phase.'})
    cat_path=APP/'viewer/catalog.json';cat=read(cat_path)
    master=next(v for v in cat['versions'] if v['id']=='R051-INTEGRATED')
    before=copy.deepcopy(master)
    for group,label in [('A','CONTROL'),('B','CANDIDATE')]:
        version=copy.deepcopy(master)
        version.update(id='R054-'+label,label='R054 · '+('原版控制' if group=='A' else '先放大後分片／局部候選'),
            record='../research/experiments/R054/WORKFLOW.md',status='EXPERIMENTAL_REVIEW',
            note='S/F02右上斜線縮短，左下殘線與腋下尖角仍在；作者尚未驗收。')
        direction=copy.deepcopy(master['directions']['S']);version['directions']={'S':direction}
        direction.update(status='EXPERIMENTAL_REVIEW',note=version['note'],playback_mode='once',
                         animation=f'../research/experiments/R054/sequences/{group}-once.apng')
        f=direction['frames'][1];recipe=read(HERE/f'composites/{group}.json')
        f.update(image=f'../research/experiments/R054/composites/{group}.png',
                 composition_record=f'../research/experiments/R054/composites/{group}.json',
                 layers=[{'id':l['id'],'label':l['id'],'image':'../'+l['source'],'sha256':l['sha256'],'paste_xy':l['paste_xy']} for l in recipe['layers']],
                 note=version['note'])
        f['sources']=[{'label':'三底10倍對照／'+b,'path':f'../research/experiments/R054/previews/seam10x-{b}.png'} for b in ['light','navy','teal']]+[
            {'label':'512全身對照','path':'../research/experiments/R054/previews/fullbody512.png'},
            {'label':'完整八格並排APNG','path':'../research/experiments/R054/sequences/PAIR-once.apng'},
            {'label':'預定允許區','path':'../research/experiments/R054/masks/allowed1254.png'}]
        if any(v['id']==version['id'] for v in cat['versions']):raise ValueError('Existing version')
        cat['versions'].insert(-1,version)
    if next(v for v in cat['versions'] if v['id']=='R051-INTEGRATED')!=before:
        raise ValueError('Master changed')
    cat_path.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for stage,output,verdict in [('design','contract-v3.json','PASS'),('compose','composites/B.json','PASS'),('frame_review','reviews/astra-art.json','REVIEW')]:
        record_event(APP,{'event_id':'R054-'+stage,'round_id':'R054','actor':'root',
            'action':'atk01','direction':'S','frame':'F02','stage':stage,'execution':'DONE','verdict':verdict,
            'operation':'固定範圍的原生分片順序對照','reason':'實際BODY/袖座/肩甲插層下驗證單臂改善；不升主版',
            'inputs':[str((HERE/'contract-v3.json').relative_to(APP))],
            'outputs':[str((HERE/output).relative_to(APP))],
            'checks':[{'name':'mechanical_scope','verdict':'PASS','source':'research/experiments/R054/results.json'}],
            'owner_review':{'status':'NOT_REVIEWED','source':None}})
    print(json.dumps({'registered_versions':['R054-CONTROL','R054-CANDIDATE'],'stage_events':3,'stage_board_refresh':'ROOT_MUST_RUN_EXPLICITLY_AFTER_INTEGRATION'}))


if __name__=='__main__':main()
