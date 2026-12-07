"""Append actual full-body disposition without promoting the local candidate."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def text(path,value):
    with path.open('x',encoding='utf-8') as stream:stream.write(value.strip()+'\n')


def main():
    report=read(BASE/'checks/composition.json');assert report['outside_mapped_window_changed_pixels']==0
    review={'source':'Actual existing /root/astra_art_review final response;root transcription','status':'SINGLE_FRAME_DIAGNOSTIC_REVIEWED',
        'actual_native_composites_viewed':['CONTROL','CANDIDATE'],'actual_three_backgrounds_viewed':['light','navy','teal'],'gameplay_canvas_preview':512,
        'B_only_broken_wrist_or_blade_or_new_navy_band':'NOT_OBSERVED_IN_REVIEWED_VIEWS',
        'shared_shoulder_arm':'Readable from behind silvercap via navyupperarm/elbow to graybracer; no obvious floating or duplicatecap at512',
        'shared_defects':['Short purple fringe under outer lowercap arc, especially teal background','Cap/body softer brush vs harder arm ink'],
        'grip_blade_hair':'B fingers/knuckles continuous tobracer; pommel belowfist infrontofwhitehair; bothblade edges readable totip; no observed hair color cutthrough',
        'full_perimeter_matte':'No obvious continuous halo in reviewed threebackgrounds; localized capfringe remains',
        'left_hand':'UNKNOWN_at_this_display_no_independent_chirality_support','boots':'Soles below fixedpivotline, more on screenleft; cannot infer slip/support/handedboots from oneframe',
        'B_R036_rightguard_and_cuff_alignment':'UNKNOWN_UNCHANGED','full_arm_length':'UNKNOWN_UNCHANGED','internal_grasp_axis':'UNKNOWN_UNCHANGED',
        'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED',
        'next':'Zero-generation SE/F02→F03→F04 paired exposure sequence with exactcommonneighbors and original90/140/65ms; onlyF03contactwindow differs. Separate shared shoulder/feet jumps from candidateonly grip/hilt/blade jumps.'}
    save(BASE/'reviews/astra-final-review.json',review)
    outcome={'id':'R037-OUTCOME','status':'DIAGNOSTIC_FULLBODY_VISUAL_SUPPORTED_GEOMETRY_UNKNOWN','method_used':'0.26','method_after':'0.26',
        'image_calls':0,'source_pose_count':1,'diagnostic_composites':2,'new_formal_character_frames':0,'new_direction_animations':0,'owner_accepted':0,
        'mechanical':{'changed_pixels':4078,'outside_mapped_window_changed_pixels':0,'common_layers_equal':3,'fresh_canvas':True,'guide_RGB_reads':0,'exact_recipe_replay_changed_pixels':0},
        'B_visible_body_join':'SUPPORTED_IN_REVIEWED_SINGLE_FRAME','B_alignment':'UNKNOWN_UNCHANGED_FROM_R036',
        'shared_defects':review['shared_defects'],'other_unknowns':['left handchirality','bootslaterality','fullarmlength','internalgraspaxis','groundcontact/motion'],
        'candidateonly_new_defects_observed':0,'absence_scope':'Reviewednative1254,512andthreebackground views only, not anatomical acceptance',
        'journal_decision':'No separatepost for closely related singleframe followup; L044 remains boundedR036story. Evaluate distinct crossframe findings next.',
        'next':review['next']}
    save(BASE/'outcome.json',outcome)
    text(BASE/'WORKFLOW.md','''
# R037：把同一握持窗放回完整人物

文件ID：LAYER-R037-WORKFLOW｜2026-11-28｜狀態：零生成、兩張全身診斷；局部B保留，正式採用0。

1. 讀R036凍結結果與Astra建議。優先做同一SE/F03完整人物，區分共用肩臂問題與候選接觸窗問題，不再重標精度不足的袖口。
2. 保存19個實際來源與hash。BODY用R016未scope的清舊肩甲2D來源；socket、cap也用未scope完整來源。不把R016最終圖或ORIGINAL-outside-repair當背景，避免殘留舊臂。
3. 核舊R015投影512五個點乘2，對R031新1024目標最大差0.00452，符合原四捨五入。BODY舊登錄、1254/512輸出、固定pivot均可追。這是共同座標證明，不是實圖骨架接受。
4. 控制組由完整原劍在下、完整臂手在上，逐RGBA重建R036基準；候選僅固定96窗換成R036B。完整父臂與劍另存，不只保留被遮住後的殘片。
5. 呼叫前契約固定零預算、兩版相同層序與舊SE/F03遮擋策略、輸出畫布、原生／512／三底判據及停止條件。Astra逐核19來源，許可本格診斷。
6. 既有前後mask只作固定共同政策，NN到1254，把完整RIGHT分前後兩片；兩片逐通道合回完整原圖。此mask是舊圖形深度近似，不能宣稱新輪廓遮擋已驗證。
7. 使用原compose_locked在乾淨透明畫布依序貼RIGHT-back、BODY、socket、RIGHT-front、最後cap。匯出器FORMAL_AI_ART只是來源類型enum，本輪診斷仍productionfalse，未升正式來源。
8. 程式精確重播兩配方，3共享圖層逐位相同。最終4078變動像素全在13924像素的映射窗支撐內，窗外0；原圖、mask、分層、座標與配方皆留存，guide RGB讀取0。
9. 產原生1254淺／深藍／青底及共同512縮覽、固定肩口與握持裁窗。橘線只是原pivot的顯示參照，沒有畫進透明結果，也沒有把鞋底移到線上。
10. Astra實看兩原生全身及三底縮覽。兩版可由肩甲後的上臂讀到肘、護腕、握手與劍尖；未見B獨有斷腕、斷刃或新增袖布。兩版仍共用cap紫邊、柔硬筆觸落差；這些不能歸因於B。
11. 左手掌向、左右鞋楦、完整臂長與拳內軸仍未知。鞋底在固定線下方是可見現象，單格不足以判滑步或承重；R036兩項定位未知照留。正式人物、方向動畫、作者接受皆0。
12. 沿用原檢視器新增兩單格版本，保留圖層與半透明合成預覽。下一輪用相同F02/F04接兩版F03，按90/140/65ms各播一次，檢B獨有握點或刃線跳動；共用肩腳跳動分開記。

```mermaid
flowchart TD
A["19來源與共同投影座標"]
B["完整父臂劍；只替換96握持窗"]
C["同遮擋、同身體肩甲、乾淨畫布"]
D["兩張全身；4078差異／窗外0"]
E["Astra：局部可接回，共用紫邊保留"]
F["下一輪：相同前後格的時間對照"]
A --> B
B --> C
C --> D
D --> E
E --> F
```
''')
    text(BASE/'STATISTICS.md','''
# R037 統計與判準

| 項目 | 實際結果 | 判讀範圍 |
| --- | --- | --- |
| 新image呼叫／新模型圖 | 0／0 | 全部引用已凍結來源 |
| 姿勢／診斷合成 | 1／2 | 同SE/F03控制及候選，不是兩獨立姿勢 |
| 程式檢查 | 兩配方重播差0、前後片完整重組 | 只證來源與實作 |
| 候選對控制 | 4078變動px／13924映射窗px | 窗外0，3共享圖層相同 |
| AI單格可見接續 | 兩版均可讀 | B未見獨有斷腕、斷刃或袖布；非全部解剖通過 |
| AI共用外觀缺陷類別 | 2 | cap紫邊、身體肩甲較軟而臂墨線較硬 |
| B必要定位 | 2支持／2UNKNOWN | 沿用R036，不新評分 |
| 新正式格／方向動畫／作者接受 | 0／0／0 | 所有診斷不當正式成果 |

原生、三底、裁窗是同兩張合成的不同顯示，不能加成多個成功候選。左掌、鞋楦、骨長、內握軸與跨格連續性仍未通過。
''')
    text(BASE/'ASSESSMENT.md','''
# R037 改善、限制及下一步

本格建立可重現的乾淨全身對照：BODY／socket／cap與完整父臂劍共同座標可追，候選差異只在固定握持窗。這讓上一輪局部候選能放回整人物實看，且不混入舊final殘臂或3D色塊。

Astra在原生與512縮覽未見候選獨有的斷腕、斷刃或第二布邊，維持局部候選。共同肩口可讀，沒有根據再為這格改肩根；保留cap下弧紫邊與筆觸落差。單格讀得通不等於相鄰格握點不跳。

舊深度mask僅固定共同政策，不是新圖像重建；完整臂長、內握軸及R036兩點UNKNOWN不變。靴底低於固定pivot線與左右鞋外觀也未通過，沒有移腳或重置地面線求過關。

下一輪零生成三格時間對照：相同SE/F02與F04，中間分別放CONTROL與B-F03，依原90/140/65ms一次播放。評B獨有變化，兩組共同跳動另列，不能拿候選單格順眼當動作已完成。此階段未新增日誌，避免與L044握持接續主題重複；有獨立跨格發現再開新篇。
''')
    catalogpath=APP/'viewer/catalog.json';before=catalogpath.read_bytes();catalog=json.loads(before)
    with (BASE/'checks/catalog-before-final-review.json').open('xb') as stream:stream.write(before)
    for version in catalog['versions']:
        if version['id'].startswith('R037-'):
            version['status']=outcome['status'];frame=version['directions']['SE']['frames'][0];frame['verdict']=outcome['status']
            frame['note']='Astra單格未見B獨有斷接；共用cap紫邊／筆觸落差保留，定位與骨長UNKNOWN，正式採用0。'
    catalogpath.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    hist=BASE/'history/before-entry-update';hist.mkdir(parents=True)
    for name in ['00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/name,hist/name)
    entry=APP/'00_START_HERE.md';content=entry.read_text('utf-8').replace('版本0.29','版本0.30',1)
    lines=content.splitlines(keepends=True);lines.insert(4,'2026-11-28 R037零生成全身對照：共同座標、5層配方可重播，4078像素差異全在固定握持窗；Astra未見B獨有斷接，共用cap紫邊與筆觸落差保留。仍0正式格／動畫，下一輪核前後格連續性。[全身診斷](http://127.0.0.1:8765/viewer/?v=R037#version=R037-CANDIDATE&direction=SE&frame=0&inspection=R037-pair) · [流程](evidence/experiments/R037/WORKFLOW.md) · [L044日誌](devlogs/index.html)（草稿）。\n\n');entry.write_bytes(''.join(lines).encode())
    plan=APP/'EXPERIMENT_PLAN.md';content=plan.read_text('utf-8').replace('版本：0.24','版本：0.25',1)
    content+='\n## R037單格全身完成／下一輪三格對照（2026-11-28）\n\n乾淨全身同層對照可重播，窗外差異0。Astra未見B獨有握持斷接，共同cap紫邊及筆觸落差保留，無新正式來源。下一輪固定F02/F04及90/140/65ms，只換中間F03握持窗，將B獨有握點／護手／刃線跳動與共享肩腳問題分開。方法仍0.26，尚未新八方向驗證。\n';plan.write_bytes(content.encode())
    record_tail()


def record_tail():
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    from build_stage_board import build
    prefix='evidence/experiments/R037/'
    for stage,key,files in [('design','S01-CONTRACT',['contracts/trial-v1.json']),('register','S02-COMMON-COORDINATES',['checks/input-coordinate-proof.json']),
        ('compose','S03-CLEAN-PAIR',['checks/composition.json','composites/CONTROL.png','composites/CANDIDATE.png']),
        ('frame_review','S04-VISIBLE-JOINS',['reviews/astra-final-review.json','outcome.json']),('archive','S05-ARCHIVE',['WORKFLOW.md','STATISTICS.md'])]:
        event={'event_id':'R037-'+key,'round_id':'R037','actor':'root+existing Astra','action':'atk01','direction':'SE','frame':'CLIP' if stage in ['design','archive'] else 'F03',
            'stage':stage,'execution':'DONE','verdict':'UNKNOWN','operation':'零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記',
            'reason':'優先把來源放回完整人物，保留共同紫邊／筆觸問題，不升正式來源',
            'inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+n for n in files],'checks':[{'name':'mechanical_window_preservation','verdict':'PASS','source':prefix+'checks/composition.json'},{'name':'full_art_acceptance','verdict':'UNKNOWN'}]}
        if stage=='archive':event['archive_scope']='TRIAL'
        record_event(APP,event)
    build(APP)
    srcpath=APP/'evidence/workflows/report-sources.json';sources=read(srcpath)
    for suffix,name in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:sources['sources'].append({'method':'R037'+suffix,'source_md':prefix+name})
    srcpath.write_bytes((json.dumps(sources,ensure_ascii=False,indent=2)+'\n').encode())
    from build_workflow_report import build as build_report
    build_report(APP)
    event={'event_id':'EV-075','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R037_SINGLE_FRAME_FULLBODY_DIAGNOSTIC_SAME_WINDOW_ONLY',
        'method_used':'0.26','method_after':'0.26','image_calls':0,'diagnostic_composites':2,'new_final_frames':0,'owner_acceptance':'NOT_REVIEWED','record':prefix+'outcome.json'}
    evolution=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-075' for v in evolution.read_text('utf-8').splitlines() if v.strip())
    with evolution.open('a',encoding='utf-8') as stream:stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    print('R037_ACTUAL_REVIEW_AND_NEXT_CROSSFRAME_QUESTION_DOCUMENTED')


if __name__=='__main__':record_tail() if '--resume-stages' in sys.argv else main()
